def check_offer_cost_guardrail(customers, guardrail_pct=0.08):
    if guardrail_pct != 0.08:
        raise ValueError("Offer cost guardrail must be 8%")

    expected_value_saved = sum(
        customer["churn_probability"] * customer["customer_12_month_spend"]
        for customer in customers
        if customer["group"] == "treatment"
    )

    total_offer_cost = sum(
        customer["offer_cost"]
        for customer in customers
        if customer["group"] == "treatment"
    )

    max_allowed_cost = expected_value_saved * guardrail_pct

    return {
        "expected_value_saved": expected_value_saved,
        "total_offer_cost": total_offer_cost,
        "max_allowed_cost": max_allowed_cost,
        "within_guardrail": total_offer_cost <= max_allowed_cost
    }
