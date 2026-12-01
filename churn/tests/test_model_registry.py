"""Unit tests for ModelRegistry and F-04 time-split training."""

import pytest

from churn.features.snapshot_feature import SnapshotFeature
from churn.models.model_registry import ModelRegistry, time_split_snapshots


def test_model_registry_validation() -> None:
    model = ModelRegistry(
        model_version="v1.0.0",
        trained_at="2026-12-01T10:00:00Z",
        auc_test=0.82,
        precision_top_decile=0.65,
        features=["recency_days", "frequency_365d"],
        file_path="models/churn_v1.pkl",
    )
    assert model.model_version == "v1.0.0"

    with pytest.raises(ValueError):
        ModelRegistry("v1.0", "2026-12-01", 1.2, 0.5, ["recency_days"], "m.pkl")


def test_time_split_snapshots_no_leakage() -> None:
    records = [
        SnapshotFeature("CUST-01", "2026-07-31", 10, 4, 200.0, 50.0, 0.1, 0.5, 3, 100, 0),
        SnapshotFeature("CUST-02", "2026-08-31", 20, 3, 150.0, 50.0, 0.2, 0.4, 2, 80, 0),
        SnapshotFeature("CUST-03", "2026-09-15", 45, 2, 100.0, 50.0, 0.3, 0.3, 1, 50, 1),
        SnapshotFeature("CUST-04", "2026-10-01", 95, 1, 40.0, 40.0, 0.5, 0.1, 0, 10, 1),
    ]
    train, val, test = time_split_snapshots(records, "2026-08-31", "2026-09-30")

    assert [r.customer_id for r in train] == ["CUST-01", "CUST-02"]
    assert [r.customer_id for r in val] == ["CUST-03"]
    assert [r.customer_id for r in test] == ["CUST-04"]
    assert max(r.snapshot_date for r in train) <= "2026-08-31"
    assert min(r.snapshot_date for r in test) > "2026-09-30"
