import pytest

from churn.reporting.guardrail import check_offer_cost_guardrail


def test_guardrail_passes_when_offer_cost_is_within_limit():
    customers = [
        {"churn_probability": 0.8, "spend_12m": 100000},
        {"churn_probability": 0.5, "spend_12m": 40000}
    ]

    result = check_offer_cost_guardrail(7000, customers)

    assert result["expected_value_saved"] == 100000
    assert result["max_offer_cost"] == 8000
    assert result["guardrail_ok"] is True


def test_guardrail_fails_when_offer_cost_exceeds_limit():
    customers = [
        {"churn_probability": 0.8, "spend_12m": 100000},
        {"churn_probability": 0.5, "spend_12m": 40000}
    ]

    result = check_offer_cost_guardrail(9000, customers)

    assert result["expected_value_saved"] == 100000
    assert result["max_offer_cost"] == 8000
    assert result["guardrail_ok"] is False


def test_guardrail_passes_when_offer_cost_equals_limit():
    customers = [
        {"churn_probability": 1.0, "spend_12m": 100000}
    ]

    result = check_offer_cost_guardrail(8000, customers)

    assert result["guardrail_ok"] is True


def test_negative_offer_cost_raises_error():
    with pytest.raises(ValueError):
        check_offer_cost_guardrail(-100, [])


def test_invalid_churn_probability_raises_error():
    customers = [
        {"churn_probability": 1.5, "spend_12m": 100000}
    ]

    with pytest.raises(ValueError):
        check_offer_cost_guardrail(5000, customers)


def test_negative_spend_raises_error():
    customers = [
        {"churn_probability": 0.8, "spend_12m": -100000}
    ]

    with pytest.raises(ValueError):
        check_offer_cost_guardrail(5000, customers)