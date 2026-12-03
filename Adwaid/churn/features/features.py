from dataclasses import dataclass
from datetime import date


@dataclass
class SnapshotFeature:
    customer_id: str
    snapshot_date: str
    recency_days: int
    frequency_365d: int
    monetary_365d: float
    avg_basket_365d: float
    days_between_last_two_purchases: int | None = None
    share_discount_orders_90d: float = 0.0
    categories_bought_365d: int = 0
    email_open_rate_90d: float = 0.0
    app_sessions_30d: int = 0
    loyalty_points_balance: int = 0
    label_churn: bool | None = None

    def __repr__(self) -> str:
        return (
            f"SnapshotFeature(customer_id={self.customer_id!r}, "
            f"snapshot_date={self.snapshot_date!r}, label_churn={self.label_churn!r})"
        )


def _to_date(value) -> date:
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value))


def filter_without_leakage(records: list[dict], snapshot_date: str, date_key: str = "order_date") -> list[dict]:
    snap = _to_date(snapshot_date)
    return [row for row in records if _to_date(row[date_key]) <= snap]


def build_snapshot_feature(
    customer_id: str,
    snapshot_date: str,
    transactions: list[dict],
    label_churn: bool | None = None,
) -> SnapshotFeature:
    snap = _to_date(snapshot_date)
    safe_txns = filter_without_leakage(transactions, snapshot_date)

    dates_sorted = sorted(_to_date(t["order_date"]) for t in safe_txns)
    if dates_sorted:
        recency_days = max(0, (snap - dates_sorted[-1]).days)
    else:
        recency_days = 999

    win_365 = [t for t in safe_txns if (snap - _to_date(t["order_date"])).days <= 365]
    frequency_365d = len(win_365)
    monetary_365d = round(sum(float(t.get("amount", 0.0)) for t in win_365), 2)
    avg_basket_365d = round(monetary_365d / frequency_365d, 2) if frequency_365d > 0 else 0.0

    if len(dates_sorted) >= 2:
        gap = (dates_sorted[-1] - dates_sorted[-2]).days
    else:
        gap = None

    win_90 = [t for t in safe_txns if 0 <= (snap - _to_date(t["order_date"])).days <= 90]
    discount_90 = sum(1 for t in win_90 if bool(t.get("is_discount", False)))
    share_discount_90d = round(discount_90 / len(win_90), 4) if win_90 else 0.0

    categories = {t.get("category") for t in win_365 if t.get("category")}
    categories_bought_365d = len(categories)

    return SnapshotFeature(
        customer_id=customer_id,
        snapshot_date=snap.isoformat(),
        recency_days=recency_days,
        frequency_365d=frequency_365d,
        monetary_365d=monetary_365d,
        avg_basket_365d=avg_basket_365d,
        days_between_last_two_purchases=gap,
        share_discount_orders_90d=share_discount_90d,
        categories_bought_365d=categories_bought_365d,
        label_churn=label_churn,
    )