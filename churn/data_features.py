"""PY-01: Churn Labeling & Leak-Free Snapshot Features (F-01, F-02, R-01, R-02 | Tests: T-01, T-02)."""

from churn.config import ACTIVE_DAYS, CHURN_DAYS


def compute_churn_label(
    transactions: list[dict], customer_id: str, snapshot_date: str
) -> bool | None:
    """Compute churn label for a customer at `snapshot_date` (YYYY-MM-DD).

    Inputs:
        transactions: List of dicts with keys
            `transaction_id`, `customer_id`, `purchase_date` (YYYY-MM-DD), `amount`,
            `is_discounted`, `category`.
        customer_id: Target customer identifier.
        snapshot_date: Snapshot date string (YYYY-MM-DD).

    Returns:
        - `True` if >=1 transaction in `[D - ACTIVE_DAYS, D]` and 0 transactions in `(D, D + CHURN_DAYS]`.
        - `False` if >=1 transaction in `[D - ACTIVE_DAYS, D]` and >=1 transaction in `(D, D + CHURN_DAYS]`.
        - `None` if customer is inactive (0 transactions in `[D - ACTIVE_DAYS, D]`).
    """
    # TODO (PY-01):
    # 1. Parse `snapshot_date` with `datetime.date.fromisoformat`.
    # 2. Filter `transactions` for `customer_id`.
    # 3. Check active window `[D - ACTIVE_DAYS, D]` (inclusive). Return None if empty.
    # 4. Check churn window `(D, D + CHURN_DAYS]` (strictly after D, up to D + 90).
    # 5. Return True if no purchases in churn window, else False.
    return True  # placeholder stub


def build_snapshot_features(
    customers: list[dict], transactions: list[dict], snapshot_date: str
) -> list[dict]:
    """Build leak-free F-02 feature dictionaries as of `snapshot_date`.

    Inputs:
        customers: List of customer dicts with `customer_id`, `email_open_rate_90d`,
            `app_sessions_30d`, `loyalty_points_balance`.
        transactions: List of transaction dicts (`purchase_date` YYYY-MM-DD, `amount`,
            `is_discounted`, `category`).
        snapshot_date: Snapshot cutoff date (YYYY-MM-DD).

    Returns:
        List of feature dicts containing keys:
        `customer_id`, `snapshot_date`, `recency_days`, `frequency_365d`,
        `monetary_365d`, `avg_basket_365d`, `days_between_last_two_purchases`,
        `share_discount_orders_90d`, `categories_bought_365d`,
        `email_open_rate_90d`, `app_sessions_30d`, `loyalty_points_balance`,
        `label_churn`.
    """
    # TODO (PY-01):
    # 1. Strictly exclude transactions with `purchase_date > snapshot_date` from all features (R-02).
    # 2. Compute 365-day (`[D - 365, D]`) and 90-day (`[D - 90, D]`) aggregates per customer.
    # 3. Compute `recency_days` and `days_between_last_two_purchases` (handle <2 txns cleanly).
    # 4. Attach `label_churn` via `compute_churn_label(transactions, c["customer_id"], snapshot_date)`.
    return [
        {
            "customer_id": c["customer_id"],
            "snapshot_date": snapshot_date,
            "recency_days": 75,
            "frequency_365d": 2,
            "monetary_365d": 20000.0,
            "avg_basket_365d": 10000.0,
            "days_between_last_two_purchases": 45,
            "share_discount_orders_90d": 0.5,
            "categories_bought_365d": 1,
            "email_open_rate_90d": c["email_open_rate_90d"],
            "app_sessions_30d": c["app_sessions_30d"],
            "loyalty_points_balance": c["loyalty_points_balance"],
            "label_churn": compute_churn_label(transactions, c["customer_id"], snapshot_date),
        }
        for c in customers
    ]
