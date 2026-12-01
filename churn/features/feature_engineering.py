"""F-01 Churn labeling and F-02 leak-free feature engineering (RET-CP-05)."""

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

from churn.features.snapshot_feature import SnapshotFeature


@dataclass(frozen=True)
class CustomerFeaturesResult:
    snapshot: SnapshotFeature
    days_between_last_two_purchases: int | None


def _parse_date(value: str | date) -> date:
    return value if isinstance(value, date) else date.fromisoformat(str(value).strip())


def compute_churn_label(
    orders: list[dict[str, Any]],
    snapshot_date: str | date,
    churn_days: int = 90,
    active_days: int = 365,
) -> int | None:
    """Compute F-01 churn label at snapshot date D.

    Returns:
      - None if the customer had no purchase in the active_days window before/on D.
      - 1 if active in prior active_days AND no purchase in (D, D + churn_days].
      - 0 otherwise.
    """
    d = _parse_date(snapshot_date)
    active_start = d - timedelta(days=active_days)
    future_end = d + timedelta(days=churn_days)

    order_dates = [_parse_date(o["order_date"]) for o in orders]
    had_prior_order = any(active_start <= dt <= d for dt in order_dates)
    if not had_prior_order:
        return None

    had_future_order = any(d < dt <= future_end for dt in order_dates)
    return 0 if had_future_order else 1


def compute_customer_features(
    customer_id: str,
    orders: list[dict[str, Any]],
    snapshot_date: str | date,
    email_open_rate_90d: float = 0.0,
    app_sessions_30d: int = 0,
    loyalty_points_balance: int = 0,
    churn_days: int = 90,
    active_days: int = 365,
) -> CustomerFeaturesResult:
    """Compute F-02 features strictly using orders <= snapshot_date D (no leakage)."""
    d = _parse_date(snapshot_date)
    window_365 = d - timedelta(days=active_days)
    window_90 = d - timedelta(days=90)

    # Strictly filter to data <= D to prevent future leakage
    past_orders = sorted(
        (o for o in orders if _parse_date(o["order_date"]) <= d),
        key=lambda o: _parse_date(o["order_date"]),
    )
    if not past_orders:
        raise ValueError(f"Customer {customer_id} has no orders on or before {d.isoformat()}.")

    past_dates = [_parse_date(o["order_date"]) for o in past_orders]
    recency_days = (d - past_dates[-1]).days
    days_between = (past_dates[-1] - past_dates[-2]).days if len(past_dates) >= 2 else None

    orders_365 = [o for o in past_orders if _parse_date(o["order_date"]) >= window_365]
    frequency_365d = len(orders_365)
    monetary_365d = round(sum(float(o["amount"]) for o in orders_365), 2)
    avg_basket_365d = round(monetary_365d / frequency_365d, 2) if frequency_365d else 0.0

    orders_90 = [o for o in past_orders if _parse_date(o["order_date"]) >= window_90]
    discount_90 = sum(1 for o in orders_90 if o.get("is_discounted", False))
    share_discount_90d = round(discount_90 / len(orders_90), 4) if orders_90 else 0.0

    label = compute_churn_label(orders, d, churn_days=churn_days, active_days=active_days)
    if label is None:
        raise ValueError(f"Customer {customer_id} is ineligible at {d.isoformat()} (no 365d activity).")

    snapshot = SnapshotFeature(
        customer_id=customer_id,
        snapshot_date=d.isoformat(),
        recency_days=recency_days,
        frequency_365d=frequency_365d,
        monetary_365d=monetary_365d,
        avg_basket_365d=avg_basket_365d,
        share_discount_orders_90d=share_discount_90d,
        email_open_rate_90d=email_open_rate_90d,
        app_sessions_30d=app_sessions_30d,
        loyalty_points_balance=loyalty_points_balance,
        label_churn=label,
    )
    return CustomerFeaturesResult(snapshot=snapshot, days_between_last_two_purchases=days_between)


if __name__ == "__main__":
    sample_orders = [
        {"order_date": "2026-03-01", "amount": 120.0, "is_discounted": False},
        {"order_date": "2026-07-15", "amount": 80.0, "is_discounted": True},
        {"order_date": "2026-10-10", "amount": 500.0, "is_discounted": False},  # future relative to 2026-08-31
    ]
    res = compute_customer_features(
        customer_id="cust-101",
        orders=sample_orders,
        snapshot_date="2026-08-31",
        email_open_rate_90d=0.45,
        app_sessions_30d=4,
        loyalty_points_balance=250,
    )
    print(res)
