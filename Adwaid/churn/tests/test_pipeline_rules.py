import pytest

from Adwaid.churn.features.label import compute_churn_label
from Adwaid.churn.models.baseline import predict_baseline_churn
from Adwaid.churn.journeys.eligibility import check_eligibility
from Adwaid.churn.journeys.assign import assign_group
from Adwaid.churn.reporting.uplift import compute_uplift
from Adwaid.churn.reporting.guardrail import compute_expected_value_saved, check_guardrail


def test_f01_r01_churn_label():
    assert compute_churn_label("2026-10-01", ["2026-04-10", "2026-09-01"]) == "churned"
    assert compute_churn_label("2026-10-01", ["2026-04-10", "2026-10-15"]) == "retained"
    assert compute_churn_label("2026-10-01", []) == "retained"


def test_f03_baseline_churn():
    p1 = predict_baseline_churn(90, 2)
    p2 = predict_baseline_churn(180, 1)
    assert isinstance(p1, (int, float)) and 0.0 <= p1 <= 1.0
    assert isinstance(p2, (int, float)) and 0.0 <= p2 <= 1.0
    assert p2 >= p1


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