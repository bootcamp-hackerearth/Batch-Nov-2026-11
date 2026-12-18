"""PY-01: Churn Labeling & Leak-Free Snapshot Features (F-01, F-02, R-01, R-02 | Tests: T-01, T-02)."""

from datetime import date, datetime, timedelta

from churn.config import ACTIVE_DAYS, CHURN_DAYS


def _parse_date(date_str: str) -> date:
    """Parse an ISO YYYY-MM-DD date string into a `datetime.date`."""
    return datetime.strptime(date_str, "%Y-%m-%d").date()


def compute_churn_label(
    transactions: list[dict], customer_id: str, snapshot_date: str
) -> bool | None:
    """Compute churn label for a customer at `snapshot_date` (YYYY-MM-DD).

    Returns:
        - `True` if >=1 transaction in `[D - ACTIVE_DAYS, D]` and 0 transactions in `(D, D + CHURN_DAYS]`.
        - `False` if >=1 transaction in `[D - ACTIVE_DAYS, D]` and >=1 transaction in `(D, D + CHURN_DAYS]`.
        - `None` if customer is inactive (0 transactions in `[D - ACTIVE_DAYS, D]`).
    """
    d = _parse_date(snapshot_date)
    active_start = d - timedelta(days=ACTIVE_DAYS)
    churn_end = d + timedelta(days=CHURN_DAYS)

    customer_dates = [
        _parse_date(t["purchase_date"])
        for t in transactions
        if t["customer_id"] == customer_id
    ]

    has_active_txn = any(active_start <= txn_date <= d for txn_date in customer_dates)
    if not has_active_txn:
        return None

    has_future_txn = any(d < txn_date <= churn_end for txn_date in customer_dates)
    return not has_future_txn


def build_snapshot_features(
    customers: list[dict], transactions: list[dict], snapshot_date: str
) -> list[dict]:
    """Build leak-free F-02 feature dictionaries as of `snapshot_date`.

    Strictly excludes every transaction with `purchase_date > snapshot_date` (R-02)
    and skips inactive customers with 0 transactions in `[D - ACTIVE_DAYS, D]`.
    """
    d = _parse_date(snapshot_date)
    active_start = d - timedelta(days=ACTIVE_DAYS)
    window_90d_start = d - timedelta(days=CHURN_DAYS)

    features: list[dict] = []
    for customer in customers:
        cid = customer["customer_id"]

        # Strict no-leakage filter: only transactions inside [D - ACTIVE_DAYS, D].
        active_txns = [
            (txn, _parse_date(txn["purchase_date"]))
            for txn in transactions
            if txn["customer_id"] == cid
            and active_start <= _parse_date(txn["purchase_date"]) <= d
        ]
        if not active_txns:
            continue

        dates_desc = sorted((txn_date for _, txn_date in active_txns), reverse=True)
        frequency_365d = len(active_txns)
        monetary_365d = round(sum(float(txn["amount"]) for txn, _ in active_txns), 2)
        avg_basket_365d = round(monetary_365d / frequency_365d, 2)
        recency_days = (d - dates_desc[0]).days
        days_between_last_two = (
            (dates_desc[0] - dates_desc[1]).days if frequency_365d >= 2 else None
        )

        txns_90d = [txn for txn, txn_date in active_txns if window_90d_start <= txn_date <= d]
        if txns_90d:
            discounted_90d = sum(1 for txn in txns_90d if txn.get("is_discounted") is True)
            share_discount_orders_90d = round(discounted_90d / len(txns_90d), 4)
        else:
            share_discount_orders_90d = 0.0

        categories_bought_365d = len({txn["category"] for txn, _ in active_txns})

        features.append(
            {
                "customer_id": cid,
                "snapshot_date": snapshot_date,
                "recency_days": recency_days,
                "frequency_365d": frequency_365d,
                "monetary_365d": monetary_365d,
                "avg_basket_365d": avg_basket_365d,
                "days_between_last_two_purchases": days_between_last_two,
                "share_discount_orders_90d": share_discount_orders_90d,
                "categories_bought_365d": categories_bought_365d,
                "email_open_rate_90d": round(float(customer["email_open_rate_90d"]), 4),
                "app_sessions_30d": int(customer["app_sessions_30d"]),
                "loyalty_points_balance": int(customer["loyalty_points_balance"]),
                "label_churn": compute_churn_label(transactions, cid, snapshot_date),
            }
        )

    return features
