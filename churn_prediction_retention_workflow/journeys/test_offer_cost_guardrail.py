
import pandas as pd
import pytest

from churn_prediction_retention_workflow.journeys.offer_cost_guardrail import (
    prepare_treated_customers,
    evaluate_offer_cost_guardrail,
)


def test_t08_guardrail_rejects_excessive_cost():
    customers = pd.DataFrame({
        "customer_id": ["CUST001"],
        "churn_probability": [0.50],
        "customer_12_month_spend": [200000.00],
    })

    report = evaluate_offer_cost_guardrail(customers, 9000)

    assert report["expected_value_saved"] == 100000
    assert report["max_allowed_offer_cost"] == 8000
    assert report["guardrail_ok"] is False


def test_guardrail_accepts_cost_within_limit():
    customers = pd.DataFrame({
        "customer_id": ["CUST001"],
        "churn_probability": [0.50],
        "customer_12_month_spend": [200000.00],
    })

    report = evaluate_offer_cost_guardrail(customers, 8000)

    assert report["guardrail_ok"] is True


def test_guardrail_accepts_cost_below_limit():
    customers = pd.DataFrame({
        "customer_id": ["CUST001"],
        "churn_probability": [0.50],
        "customer_12_month_spend": [200000.00],
    })

    report = evaluate_offer_cost_guardrail(customers, 5000)

    assert report["guardrail_ok"] is True


def test_negative_offer_cost_is_rejected():
    customers = pd.DataFrame({
        "customer_id": ["CUST001"],
        "churn_probability": [0.50],
        "customer_12_month_spend": [200000.00],
    })

    with pytest.raises(ValueError):
        evaluate_offer_cost_guardrail(customers, -100)


def test_invalid_churn_probability_is_rejected():
    customers = pd.DataFrame({
        "customer_id": ["CUST001"],
        "churn_probability": [1.5],
        "customer_12_month_spend": [200000.00],
    })

    with pytest.raises(ValueError):
        evaluate_offer_cost_guardrail(customers, 100)


def test_duplicate_customers_are_rejected():
    customers = pd.DataFrame({
        "customer_id": ["CUST001", "CUST001"],
        "churn_probability": [0.50, 0.50],
        "customer_12_month_spend": [200000.00, 200000.00],
    })

    with pytest.raises(ValueError):
        evaluate_offer_cost_guardrail(customers, 100)


def test_only_treatment_customers_are_included():
    assignments = pd.DataFrame({
        "campaign_id": ["C1", "C1"],
        "customer_id": ["CUST001", "CUST002"],
        "group": ["treatment", "control"],
        "entered_at": ["2025-10-01", "2025-10-01"],
    })

    scores = pd.DataFrame({
        "customer_id": ["CUST001", "CUST002"],
        "churn_probability": [0.50, 0.80],
    })

    transactions = pd.DataFrame({
        "customer_id": ["CUST001", "CUST002"],
        "transaction_date": ["2025-09-01", "2025-09-01"],
        "amount": [1000, 5000],
    })

    treated = prepare_treated_customers(
        assignments,
        scores,
        transactions,
    )

    assert len(treated) == 1
    assert treated.iloc[0]["customer_id"] == "CUST001"
    assert treated.iloc[0]["customer_12_month_spend"] == 1000
    assert treated.iloc[0]["churn_probability"] == 0.50
