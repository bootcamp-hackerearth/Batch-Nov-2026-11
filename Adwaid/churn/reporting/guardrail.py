def check_offer_cost_guardrail(
    total_offer_cost: float,
    treated_customers: list[dict],
    max_cost_ratio: float = 0.08,
) -> dict[str, object]:
    expected_value_saved = sum(
        float(c["churn_probability"]) * float(c["spend_12m"])
        for c in treated_customers
    )
    max_allowed_cost = expected_value_saved * max_cost_ratio
    guardrail_ok = total_offer_cost <= max_allowed_cost

    return {
        "total_offer_cost": total_offer_cost,
        "expected_value_saved": round(expected_value_saved, 2),
        "max_allowed_cost": round(max_allowed_cost, 2),
        "guardrail_ok": guardrail_ok,
    }


if __name__ == "__main__":
    sample_treated = [
        {"churn_probability": 0.75, "spend_12m": 10000.0},
        {"churn_probability": 0.80, "spend_12m": 5000.0},
    ]
    print(check_offer_cost_guardrail(total_offer_cost=800.0, treated_customers=sample_treated))