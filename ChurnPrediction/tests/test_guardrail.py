from reporting.guardrail import check_offer_cost_guardrail


def test_offer_cost_within_guardrail():
    customers = [
        {
            "group": "treatment",
            "churn_probability": 0.8,
            "customer_12_month_spend": 10000,
            "offer_cost": 500
        },
        {
            "group": "control",
            "churn_probability": 0.9,
            "customer_12_month_spend": 20000,
            "offer_cost": 0
        }
    ]

    result = check_offer_cost_guardrail(customers)

    assert result["expected_value_saved"] == 8000
    assert result["total_offer_cost"] == 500
    assert result["max_allowed_cost"] == 640
    assert result["within_guardrail"] is True


def test_offer_cost_exceeds_guardrail():
    customers = [
        {
            "group": "treatment",
            "churn_probability": 0.8,
            "customer_12_month_spend": 10000,
            "offer_cost": 700
        }
    ]

    result = check_offer_cost_guardrail(customers)

    assert result["within_guardrail"] is False