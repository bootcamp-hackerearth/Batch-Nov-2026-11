
import pytest

from churn.reporting.guardrail import check_offer_cost_guardrail


def test_guardrail_rejects_offer_cost_above_eight_percent():
    treated_customers = [
        {"churn_probability": 1.0, "spend_12m": 100_000}
    ]

    result = check_offer_cost_guardrail(
        offer_cost=9_000,
        treated_customers=treated_customers
    )

    assert result["expected_value_saved"] == 100_000
    assert result["max_offer_cost"] == 8_000
    assert result["guardrail_ok"] is False


def test_guardrail_accepts_offer_cost_below_limit():
    treated_customers = [
        {"churn_probability": 1.0, "spend_12m": 100_000}
    ]

    result = check_offer_cost_guardrail(
        offer_cost=7_500,
        treated_customers=treated_customers
    )

    assert result["expected_value_saved"] == 100_000
    assert result["max_offer_cost"] == 8_000
    assert result["guardrail_ok"] is True


def test_guardrail_accepts_offer_cost_equal_to_limit():
    treated_customers = [
        {"churn_probability": 1.0, "spend_12m": 100_000}
    ]

    result = check_offer_cost_guardrail(
        offer_cost=8_000,
        treated_customers=treated_customers
    )

    assert result["max_offer_cost"] == 8_000
    assert result["guardrail_ok"] is True


def test_guardrail_rejects_negative_offer_cost():
    with pytest.raises(ValueError, match="Offer cost cannot be negative"):
        check_offer_cost_guardrail(-1, [])


def test_guardrail_rejects_invalid_churn_probability():
    treated_customers = [
        {"churn_probability": 1.5, "spend_12m": 100_000}
    ]

    with pytest.raises(
        ValueError,
        match="Churn probability must be between 0 and 1"
    ):
        check_offer_cost_guardrail(100, treated_customers)


def test_guardrail_rejects_negative_spend():
    treated_customers = [
        {"churn_probability": 0.5, "spend_12m": -100}
    ]

    with pytest.raises(
        ValueError,
        match="12-month spend cannot be negative"
    ):
        check_offer_cost_guardrail(100, treated_customers)
