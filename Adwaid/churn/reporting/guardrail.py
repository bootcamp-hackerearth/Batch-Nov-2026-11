def check_guardrail(offer_cost, expected_value_saved):
    max_allowed_cost = expected_value_saved * 0.08
    return offer_cost <= max_allowed_cost