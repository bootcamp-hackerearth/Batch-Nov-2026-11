def generate_reasons(customer):
    reasons = []

    if customer["recency_days"] > 60:
        reasons.append(
            f"No purchase in {customer['recency_days']} days"
        )

    if customer["frequency_365d"] <= 2:
        reasons.append(
            f"Low purchase frequency: {customer['frequency_365d']} purchases in 365 days"
        )

    if customer["share_discount_orders_90d"] > 0.5:
        reasons.append(
            "High dependence on discount offers"
        )

    if customer["email_open_rate_90d"] < 0.2:
        reasons.append(
            "Low email engagement"
        )

    if customer["app_sessions_30d"] == 0:
        reasons.append(
            "No app sessions in the last 30 days"
        )

    return reasons[:3]