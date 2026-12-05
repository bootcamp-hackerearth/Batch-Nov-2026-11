from dataclasses import dataclass
from datetime import date
from Adwaid.churn.features.label import _parse_date, compute_churn_label


@dataclass
class SnapshotFeature:
    customer_id: str
    snapshot_date: str
    frequency_365d: int
    monetary_365d: float
    recency_days: int | None
    churn_label: str | None = None


def filter_without_leakage(txns: list[dict], snapshot_date: str | date) -> list[dict]:
    snap = _parse_date(snapshot_date)
    return [t for t in txns if _parse_date(t["order_date"]) <= snap]


def build_snapshot_feature(
    customer_id: str,
    snapshot_date: str | date,
    txns: list[dict],
    label_churn: bool = False,
) -> SnapshotFeature: 
    snap = _parse_date(snapshot_date)
    valid_txns = filter_without_leakage(txns, snap)
    window_start = snap.fromordinal(snap.toordinal() - 365)
    txns_365 = [t for t in valid_txns if _parse_date(t["order_date"]) >= window_start]
    frequency = len(txns_365)
    monetary = round(sum(float(t.get("amount", 0.0)) for t in txns_365), 2)
    if valid_txns:
        last_order = max(_parse_date(t["order_date"]) for t in valid_txns)
        recency: int | None = (snap - last_order).days
    else:
        last_order = None
        recency = None
    label = compute_churn_label(snap, [last_order] if last_order else []) if label_churn else None
    return SnapshotFeature(
        customer_id=customer_id,
        snapshot_date=snap.isoformat(),
        frequency_365d=frequency,
        monetary_365d=monetary,
        recency_days=recency,
        churn_label=label,
    )


if __name__ == "__main__":
    sample_txns = [
        {"order_date": "2026-05-01", "amount": 1200.0},
        {"order_date": "2026-08-10", "amount": 2500.0},
        {"order_date": "2026-10-12", "amount": 9000.0},
    ]
    feat = build_snapshot_feature("C001", "2026-10-01", sample_txns, label_churn=True)
    print("Sample SnapshotFeature:", feat)