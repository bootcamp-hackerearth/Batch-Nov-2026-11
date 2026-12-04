from Adwaid.churn.config import GUARDRAIL_PCT


def compute_expected_value_saved(treated_customers: list[dict]) -> float:
    total = 0.0
    for customer in treated_customers:
        prob = float(customer.get("churn_probability", 0.0))
        spend = float(customer.get("spend_12m", 0.0))
        total += prob * spend
    return round(total, 2)


def check_guardrail(
    offer_cost: float,
    expected_value_saved: float,
    guardrail_pct: float = GUARDRAIL_PCT,
) -> dict:
    max_allowed_cost = round(expected_value_saved * guardrail_pct, 2)
    passed = float(offer_cost) <= max_allowed_cost
    return {
        "passed": passed,
        "offer_cost": float(offer_cost),
        "max_allowed_cost": max_allowed_cost,
    }


if __name__ == "__main__":
    sample_treated = [
        {"churn_probability": 0.80, "spend_12m": 5000.0},
        {"churn_probability": 0.70, "spend_12m": 4000.0},
    ]
    evs = compute_expected_value_saved(sample_treated)
    print("Expected Value Saved:", evs)
    print("Guardrail (500):", check_guardrail(500.0, evs))
    print("Guardrail (600):", check_guardrail(600.0, evs))