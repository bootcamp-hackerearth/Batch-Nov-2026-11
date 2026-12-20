
from churn.config import GUARDRAIL_PCT


def check_offer_cost_guardrail(offer_cost, treated_customers):
    if offer_cost < 0:
        raise ValueError("Offer cost cannot be negative")

    expected_value_saved = 0

    for customer in treated_customers:
        probability = customer["churn_probability"]

        spend = customer.get(
            "monetary_365d",
            customer.get("spend_12m")
        )

        if not 0 <= probability <= 1:
            raise ValueError(
                "Churn probability must be between 0 and 1"
            )

        if spend is None:
            raise ValueError("Customer spend is missing")

        if spend < 0:
            raise ValueError(
                "12-month spend cannot be negative"
            )

        expected_value_saved += probability * spend

    max_offer_cost = (
        expected_value_saved * GUARDRAIL_PCT / 100
    )

    return {
        "expected_value_saved": expected_value_saved,
        "max_offer_cost": max_offer_cost,
        "guardrail_ok": offer_cost <= max_offer_cost
    }
