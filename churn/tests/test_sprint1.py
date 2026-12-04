"""Sprint 1 presentation tests: pytest basics, fixtures, parametrize, raises, tmp_path."""

from datetime import date
import json
from pathlib import Path
import pytest

from churn.features.snapshot_feature import SnapshotFeature
from churn.journeys.journey_assignment import JourneyAssignment
from churn.reporting.uplift import compute_uplift_ci


# ---------------------------------------------------------------------------
# 1. Basic assert (F-03 Baseline Rule)
# ---------------------------------------------------------------------------
def predict_baseline_churn(recency_days: int, frequency_365d: int) -> int:
    """Return 1 (at-risk) if inactive > 60 days and frequency <= 2, else 0."""
    return 1 if recency_days > 60 and frequency_365d <= 2 else 0


def test_baseline_churn_rule() -> None:
    assert predict_baseline_churn(recency_days=75, frequency_365d=2) == 1
    assert predict_baseline_churn(recency_days=60, frequency_365d=2) == 0
    assert predict_baseline_churn(recency_days=90, frequency_365d=5) == 0


# ---------------------------------------------------------------------------
# 2. @pytest.fixture (Reusable Cohort Data)
# ---------------------------------------------------------------------------
@pytest.fixture
def sample_campaign_records() -> list[JourneyAssignment]:
    """Provide 4 JourneyAssignment records (2 treatment, 2 control)."""
    return [
        JourneyAssignment("camp-01", "cust-01", "treatment", "SAVE20", "2026-09-01", True),
        JourneyAssignment("camp-01", "cust-02", "treatment", "SAVE20", "2026-09-01", True),
        JourneyAssignment("camp-01", "cust-03", "control", "SAVE20", "2026-09-01", False),
        JourneyAssignment("camp-01", "cust-04", "control", None, "2026-09-01", True),
    ]


def test_control_group_gets_no_offer(sample_campaign_records: list[JourneyAssignment]) -> None:
    control_items = [r for r in sample_campaign_records if r.group == "control"]
    assert len(control_items) == 2
    assert all(r.offer_code is None for r in control_items)


def test_campaign_uplift(sample_campaign_records: list[JourneyAssignment]) -> None:
    result = compute_uplift_ci(sample_campaign_records)
    assert result.treatment_rate == pytest.approx(1.0)
    assert result.control_rate == pytest.approx(0.5)
    assert result.uplift == pytest.approx(0.5)


# ---------------------------------------------------------------------------
# 3. @pytest.mark.parametrize (F-06 / R-04 & R-07 Journey Eligibility)
# ---------------------------------------------------------------------------
def is_eligible_for_journey(prob: float, band: str, opted_out: bool = False) -> bool:
    """Eligible only if prob >= 0.60, band is Gold/Platinum, and not opted out."""
    return prob >= 0.60 and band in ("Gold", "Platinum") and not opted_out


@pytest.mark.parametrize(
    "prob, band, opted_out, expected",
    [
        (0.60, "Gold", False, True),
        (0.59, "Gold", False, False),
        (0.85, "Silver", False, False),
        (0.90, "Platinum", False, True),
        (0.90, "Gold", True, False),
    ],
)
def test_journey_eligibility_boundaries(
    prob: float, band: str, opted_out: bool, expected: bool
) -> None:
    assert is_eligible_for_journey(prob, band, opted_out) is expected


# ---------------------------------------------------------------------------
# 4. pytest.raises (Validation & R-02 Leakage Guard)
# ---------------------------------------------------------------------------
def validate_snapshot_window(order_date: str, snapshot_date: str) -> None:
    """Raise ValueError if an order falls after snapshot_date (R-02)."""
    if date.fromisoformat(order_date) > date.fromisoformat(snapshot_date):
        raise ValueError(f"Future data leakage: {order_date} > {snapshot_date}")


def test_snapshot_feature_rejects_invalid_label() -> None:
    with pytest.raises(ValueError, match="label_churn"):
        SnapshotFeature("CUST-01", "2026-08-31", 10, 3, 150.0, 50.0, 0.1, 0.4, 2, 100, 2)


def test_snapshot_window_rejects_future_leakage() -> None:
    with pytest.raises(ValueError, match="leakage"):
        validate_snapshot_window("2026-09-05", "2026-08-31")


# ---------------------------------------------------------------------------
# 5. tmp_path Built-in Fixture (Project Delivery / File Safety)
# ---------------------------------------------------------------------------
def test_model_registry_json_roundtrip(tmp_path: Path) -> None:
    registry_file = tmp_path / "model_registry.json"
    payload = {"model_version": "v1.0.0", "auc_test": 0.814, "precision_top_decile": 0.68}
    registry_file.write_text(json.dumps(payload), encoding="utf-8")

    loaded = json.loads(registry_file.read_text(encoding="utf-8"))
    assert loaded["model_version"] == "v1.0.0"
