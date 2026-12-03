from Adwaid.churn.config import GUARDRAIL_PCT


def compute_expected_value_saved(treated_customers: list[dict]) -> float:
    total = 0.0
    for customer in treated_customers:
        prob = float(customer.get("churn_probability", 0.0))
        spend = float(customer.get("spend_12m", 0.0))
        total += prob * spend
    return round(total, 2)


def check_guardrail(offer_cost: float, expected_value_saved: float, guardrail_pct: float = GUARDRAIL_PCT) -> dict:
    max_allowed_cost = round(expected_value_saved * guardrail_pct, 2)
    passed = float(offer_cost) <= max_allowed_cost
    return {
        "passed": passed,
        "offer_cost": float(offer_cost),
        "max_allowed_cost": max_allowed_cost,
    }