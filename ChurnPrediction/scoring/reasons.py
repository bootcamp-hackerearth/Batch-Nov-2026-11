import pandas as pd

def generate_risk_reasons(data: pd.DataFrame) -> pd.DataFrame:
    """Generate explanations for each customer's churn risk."""

    result = data.copy()
    def get_reasons(row):
        reasons = []

        if row["recency_days"] > 60:
            reasons.append("No recent purchase")

        if row["frequency_365d"] <= 2:
            reasons.append("Low purchase frequency")

        if row["email_open_rate_90d"] < 0.20:
            reasons.append("Low email engagement")

        if row["app_sessions_30d"] < 5:
            reasons.append("Low app activity")

        return reasons

    result["risk_reasons"] = result.apply(get_reasons, axis=1)

    return result