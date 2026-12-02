def compute_expected_value_saved(customers: list[dict]) -> float:
    total = 0.0
    for c in customers:
        prob = float(c.get("churn_probability", 0.0))
        spend_12m = float(c.get("spend_12m", 0.0))
        total += prob * spend_12m
    return round(total, 2)


def check_guardrail(
    total_offer_cost: float,
    expected_value_saved: float,
    max_ratio: float = 0.08,
) -> dict:
    # R-06: Offer cost must not exceed 8 percent of expected value saved
    if total_offer_cost < 0 or expected_value_saved < 0:
        raise ValueError("total_offer_cost and expected_value_saved must be non-negative")

    max_allowed_cost = round(expected_value_saved * max_ratio, 2)
    passed = total_offer_cost <= max_allowed_cost
    return {
        "total_offer_cost": round(total_offer_cost, 2),
        "expected_value_saved": round(expected_value_saved, 2),
        "max_allowed_cost": max_allowed_cost,
        "passed": passed,
    }


if __name__ == "__main__":
    sample_custs = [
        {"churn_probability": 0.80, "spend_12m": 5000.0},
        {"churn_probability": 0.70, "spend_12m": 4000.0},
    ]
    evs = compute_expected_value_saved(sample_custs)
    print("EV saved:", evs)
    print("Pass case:", check_guardrail(500.0, evs))
    print("Fail case:", check_guardrail(600.0, evs))