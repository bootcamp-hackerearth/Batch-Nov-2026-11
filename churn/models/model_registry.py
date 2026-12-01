"""Model registry data model and F-04 time-split training helper (RET-CP-05)."""

from dataclasses import dataclass
from datetime import date
from typing import Any


@dataclass
class ModelRegistry:
    """Represents a row in the model_registry table."""

    model_version: str
    trained_at: str
    auc_test: float
    precision_top_decile: float
    features: list[str]
    file_path: str

    def __post_init__(self) -> None:
        self.model_version = self.model_version.strip()
        self.trained_at = self.trained_at.strip()
        self.file_path = self.file_path.strip()
        self.features = [f.strip() for f in self.features if f.strip()]

        if not self.model_version or not self.file_path:
            raise ValueError("model_version and file_path cannot be empty.")
        if not (0.0 <= self.auc_test <= 1.0):
            raise ValueError("auc_test must be between 0.0 and 1.0.")
        if not (0.0 <= self.precision_top_decile <= 1.0):
            raise ValueError("precision_top_decile must be between 0.0 and 1.0.")
        if not self.features:
            raise ValueError("features list cannot be empty.")


def _extract_snapshot_date(record: Any) -> date:
    """Extract ISO snapshot_date from either a dict or a SnapshotFeature-like object."""
    raw = record["snapshot_date"] if isinstance(record, dict) else record.snapshot_date
    return date.fromisoformat(str(raw).strip())


def time_split_snapshots(
    records: list[Any],
    train_cutoff: str,
    val_cutoff: str | None = None,
) -> tuple[list[Any], list[Any], list[Any]]:
    """Split snapshot_feature records strictly by snapshot_date (F-04).

    - train: snapshot_date <= train_cutoff
    - val:   train_cutoff < snapshot_date <= val_cutoff (empty if val_cutoff is None)
    - test:  snapshot_date > (val_cutoff or train_cutoff)
    """
    train_end = date.fromisoformat(train_cutoff.strip())
    val_end = date.fromisoformat(val_cutoff.strip()) if val_cutoff else None
    if val_end is not None and val_end <= train_end:
        raise ValueError("val_cutoff must be strictly after train_cutoff.")

    train: list[Any] = []
    val: list[Any] = []
    test: list[Any] = []

    for rec in records:
        snap_dt = _extract_snapshot_date(rec)
        if snap_dt <= train_end:
            train.append(rec)
        elif val_end is not None and snap_dt <= val_end:
            val.append(rec)
        else:
            test.append(rec)

    return train, val, test


if __name__ == "__main__":
    entry = ModelRegistry(
        model_version="v1.0.0",
        trained_at="2026-12-01T10:00:00Z",
        auc_test=0.814,
        precision_top_decile=0.68,
        features=["recency_days", "frequency_365d", "monetary_365d"],
        file_path="artifacts/models/churn_v1.pkl",
    )
    print(entry)

    sample_snapshots = [
        {"customer_id": "CUST-01", "snapshot_date": "2026-07-01"},
        {"customer_id": "CUST-02", "snapshot_date": "2026-08-15"},
        {"customer_id": "CUST-03", "snapshot_date": "2026-09-15"},
        {"customer_id": "CUST-04", "snapshot_date": "2026-10-15"},
    ]
    tr, va, te = time_split_snapshots(sample_snapshots, "2026-08-31", "2026-09-30")
    print(f"Split counts -> train={len(tr)}, val={len(va)}, test={len(te)}")
