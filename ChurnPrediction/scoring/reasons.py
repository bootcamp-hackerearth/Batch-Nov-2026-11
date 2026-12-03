import numpy as np


FEATURE_LABELS = {
    "recency_days": "Days since last purchase",
    "frequency_365d": "Purchase frequency in the last 365 days",
    "monetary_365d": "Total spending in the last 365 days",
    "avg_basket_365d": "Average basket value",
    "share_discount_orders_90d": "Discount order share",
    "email_open_rate_90d": "Email open rate",
    "app_sessions_30d": "App sessions in the last 30 days",
    "loyalty_points_balance": "Loyalty points balance",
}


def generate_top_reasons(shap_values, feature_values, feature_names, top_n=3):
    shap_values = np.asarray(shap_values).flatten()

    top_indices = np.argsort(np.abs(shap_values))[::-1][:top_n]

    reasons = []

    for index in top_indices:
        feature_name = feature_names[index]
        value = feature_values[feature_name]

        label = FEATURE_LABELS.get(
            feature_name,
            feature_name.replace("_", " ").title()
        )

        if isinstance(value, (float, np.floating)):
            value = round(float(value), 2)

        if shap_values[index] > 0:
            direction = "increases churn risk"
        else:
            direction = "reduces churn risk"

        reason = f"{label}: {value} ({direction})"
        reasons.append(reason)

    return reasons