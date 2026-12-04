import pytest

from Adwaid.churn.features.label import compute_churn_label
from Adwaid.churn.features.features import SnapshotFeature, build_snapshot_feature, filter_without_leakage
from Adwaid.churn.models.baseline import predict_baseline_churn
from Adwaid.churn.models.registry import ModelRegistry, is_eligible_for_promotion, register_model
from Adwaid.churn.journeys.eligibility import check_eligibility
from Adwaid.churn.journeys.assign import JourneyAssignment, assign_group, summarize_groups
from Adwaid.churn.reporting.uplift import UpliftResult, UpliftSummary, compute_uplift
from Adwaid.churn.reporting.guardrail import compute_expected_value_saved, check_guardrail
from Adwaid.churn.exception import ChurnPipelineError, LeakageError, PipelineConfigError
from Adwaid.churn.utils import iter_batches, log_step


def test_f01_r01_churn_label():
    assert compute_churn_label("2026-10-01", ["2026-04-10", "2026-06-15"]) == "churned"
    assert compute_churn_label("2026-10-01", ["2026-04-10", "2026-09-01"]) == "retained"
    assert compute_churn_label("2026-10-01", []) == "retained"


def test_f02_r02_features_and_no_leakage():
    txns = [
        {"order_date": "2026-08-01", "amount": 1000.0, "is_discount": False, "category": "Grocery"},
        {"order_date": "2026-09-15", "amount": 2000.0, "is_discount": True, "category": "Home"},
        {"order_date": "2026-10-05", "amount": 5000.0, "is_discount": True, "category": "Electronics"},
    ]
    safe = filter_without_leakage(txns, "2026-10-01")
    assert len(safe) == 2

    feat = build_snapshot_feature("C001", "2026-10-01", txns, label_churn=False)
    assert isinstance(feat, SnapshotFeature)
    assert feat.frequency_365d == 2
    assert feat.monetary_365d == 3000.0
    assert feat.recency_days == 16


def test_f03_baseline_churn():
    p1 = predict_baseline_churn(90, 2)
    p2 = predict_baseline_churn(180, 1)
    assert isinstance(p1, (int, float)) and 0.0 <= p1 <= 1.0
    assert isinstance(p2, (int, float)) and 0.0 <= p2 <= 1.0
    assert p2 >= p1


def test_r03_model_registry_promotion():
    reg: list[ModelRegistry] = []
    good_model = ModelRegistry("v1.0", "2026-10-01T00:00:00Z", 0.85, 0.31, ["recency_days"], "models/v1.pkl")
    weak_model = ModelRegistry("v0.9", "2026-09-20T00:00:00Z", 0.75, 0.25, ["recency_days"], "models/v09.pkl")

    assert is_eligible_for_promotion(good_model, 0.28) is True
    assert is_eligible_for_promotion(weak_model, 0.28) is False
    assert register_model(reg, good_model, baseline_precision=0.28) is True
    assert register_model(reg, weak_model, baseline_precision=0.28) is False
    assert len(reg) == 1


def test_f06_r04_r07_eligibility():
    res_gold = check_eligibility(0.65, "Gold")
    assert res_gold["eligible"] is True
    assert res_gold["offer_code"] == "REMINDER_OFFER"

    res_plat = check_eligibility(0.60, "Platinum")
    assert res_plat["eligible"] is True

    assert check_eligibility(0.59, "Gold")["eligible"] is False
    assert check_eligibility(0.80, "Silver")["eligible"] is False


def test_f07_r05_r07_assign_group():
    custs = [
        {"customer_id": "C001", "offer_code": "DISCOUNT_OFFER", "opted_out": False},
        {"customer_id": "C002", "offer_code": "DISCOUNT_OFFER", "opted_out": True},
        {"customer_id": "C003", "offer_code": "REMINDER_OFFER", "opted_out": False},
    ]
    res = assign_group(custs, control_pct=0.20, seed=42)
    ids = [r["customer_id"] for r in res]
    assert "C002" not in ids
    for r in res:
        if r["group"] == "control":
            assert r["offer_code"] is None

    summary = summarize_groups(res)
    assert summary["total"] == 2

    assignment = JourneyAssignment("CMP-01", "C001", "control", "DISCOUNT_OFFER", "2026-10-02")
    assert assignment.offer_code is None

    with pytest.raises(ValueError):
        assign_group(custs, control_pct=0.05)


def test_f08_uplift_report():
    report = compute_uplift(65, 100, 50, 100)
    assert round(report.uplift, 2) == 0.15
    assert "Uplift: +15.00%" in str(report)


def test_f09_r06_guardrail():
    evs = compute_expected_value_saved([
        {"churn_probability": 0.80, "spend_12m": 5000.0},
        {"churn_probability": 0.70, "spend_12m": 4000.0},
    ])
    assert evs == 6800.0
    assert check_guardrail(500.0, evs)["passed"] is True
    assert check_guardrail(600.0, evs)["passed"] is False


def test_rubric_extensions():
    assert issubclass(LeakageError, ChurnPipelineError)
    assert issubclass(PipelineConfigError, ChurnPipelineError)

    batches = list(iter_batches([1, 2, 3, 4, 5], 2))
    assert batches == [[1, 2], [3, 4], [5]]

    @log_step
    def add_two(x: int) -> int:
        return x + 2

    assert add_two(3) == 5

    base = compute_uplift(65, 100, 50, 100)
    assert isinstance(base, UpliftResult)
    summary = UpliftSummary(base, 200)
    assert summary.sample_size == 200
    assert "UpliftSummary(" in repr(summary)


if __name__ == "__main__":
    sample_summary = {
        "label_sample": compute_churn_label("2026-10-01", ["2026-04-10", "2026-06-15"]),
        "uplift_sample": str(compute_uplift(65, 100, 50, 100)),
        "guardrail_sample": check_guardrail(400.0, 6800.0),
    }
    print("Sample test runner output:", sample_summary)