from datetime import date
from Adwaid.churn.config import CHURN_DAYS


def _parse_date(value: str | date) -> date:
    if isinstance(value, date):
        return value
    return date.fromisoformat(value)


def compute_churn_label(
    reference_date: str | date,
    order_dates: list[str | date],
    churn_days: int = CHURN_DAYS,
) -> str:
    ref = _parse_date(reference_date)
    if not order_dates:
        return "retained"
    latest_order = max(_parse_date(d) for d in order_dates)
    days_since_last = (ref - latest_order).days
    return "churned" if days_since_last >= churn_days else "retained"


if __name__ == "__main__":
    ref_date = "2026-10-01"
    sample_orders = [
        ("C001", ["2026-04-10", "2026-06-15"]),
        ("C002", ["2026-08-20", "2026-09-15"]),
        ("C003", []),
    ]
    for cid, orders in sample_orders:
        print(cid, "->", compute_churn_label(ref_date, orders))