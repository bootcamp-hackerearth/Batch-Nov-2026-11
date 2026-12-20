
def generate_reasons(customer):

    reasons = []

    recency = customer.get("recency_days")
    frequency = customer.get("frequency_365d")
    discount_share = customer.get("share_discount_orders_90d")
    email_rate = customer.get("email_open_rate_90d")
    app_sessions = customer.get("app_sessions_30d")

    if recency is not None and recency > 60:
        reasons.append(
            f"No purchase in {recency} days"
        )

    if frequency is not None and frequency <= 2:
        reasons.append(
            f"Low purchase frequency: {frequency} purchases in 365 days"
        )

    if discount_share is not None and discount_share > 0.5:
        reasons.append(
            "High dependence on discount offers"
        )

    if email_rate is not None and email_rate < 0.2:
        reasons.append(
            "Low email engagement"
        )

    if app_sessions is not None and app_sessions == 0:
        reasons.append(
            "No app sessions in the last 30 days"
        )

    return reasons[:3]


def generate_top_reason_category(customer):
    """
    Select the main churn reason category using
    predefined business conditions.

    This is rule-based logic, not SHAP.
    """

    discount_share = customer.get(
        "share_discount_orders_90d"
    )

    recency = customer.get("recency_days")

    # Price-related risk
    if (
        discount_share is not None
        and discount_share > 0.5
    ):
        return "price"

    # Recency-related risk
    if (
        recency is not None
        and recency > 60
    ):
        return "recency"

    # Default category recommendation
    return "category"
