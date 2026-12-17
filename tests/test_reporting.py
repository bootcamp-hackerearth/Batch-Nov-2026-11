"""PY-05 unit tests for churn/reporting.py (T-07, T-08)."""

from churn.reporting import calculate_uplift_report, compute_expected_value_saved, evaluate_cost_guardrail

def test_calculate_uplift_report_t07():
    report = calculate_uplift_report(retained_treatment=180, n_treatment=1000, retained_control=150, n_control=1000,)
    assert report["treatment_rate"] == 0.18
    assert report["control_rate"] == 0.15
    assert round(report["uplift"], 4) == 0.03
    assert round(report["pooled_p"], 4) == 0.165
    assert round(report["se"], 4) == 0.0166
    assert round(report["ci_low"], 4) ==  -0.0025
    assert round(report["ci_high"], 4) == 0.0625
    
def test_compute_expected_value_saved():
    treated_customers = [
        {"churn_probability": 0.5, "monetary_365d": 1000.0},
        {"churn_probability": 0.25, "monetary_365d": 2000.0},
        
    ]
    assert compute_expected_value_saved(treated_customers) == 1000.0
    
def test_evaluate_cost_guardrail_t08():
    result = evaluate_cost_guardrail(offer_cost=9000, expected_value_saved=100000,)
    assert result["offer_cost"] == 9000
    assert result["value_saved"] == 100000
    assert result["max_allowed_cost"] == 8000.0
    assert result["guardrail_ok"] is False
    
def test_evaluate_cost_guardrail_within_limits():
    result = evaluate_cost_guardrail(offer_cost=8000, expected_value_saved=100000,)
    assert result["max_allowed_cost"] == 8000.0
    assert result["guardrail_ok"] is True