
"""PY-03: Customer Churn Scoring & Reason Generation (F-05, BR-01)."""


def score_customers(
    snapshot_features: list[dict], score_date: str, model_version: str = "lgbm_v1.0"
) -> list[dict]:
    """Score active customers and generate their top 3 churn reasons."""

    scores = []

    for row in snapshot_features:

        # Skip inactive customers
        if row["frequency_365d"] < 1:
            continue

        # Calculate individual risk contributions
        risks = [
            (
                min(row["recency_days"] / 180, 1) * 0.30,
                f"No purchase in {row['recency_days']} days",
            ),
            (
                max(0, (5 - row["frequency_365d"]) / 5) * 0.20,
                f"Low purchase frequency ({row['frequency_365d']} orders in 365 days)",
            ),
            (
                row["share_discount_orders_90d"] * 0.15,
                f"High dependence on discounts ({row['share_discount_orders_90d']:.0%} discounted orders)",
            ),
            (
                (1 - row["email_open_rate_90d"]) * 0.10,
                f"Low email engagement ({row['email_open_rate_90d']:.0%} open rate)",
            ),
            (
                max(0, 1 - row["app_sessions_30d"] / 10) * 0.15,
                f"Low app engagement ({row['app_sessions_30d']} sessions in 30 days)",
            ),
            (
                max(0, (3 - row["categories_bought_365d"]) / 3) * 0.10,
                f"Limited category interest ({row['categories_bought_365d']} categories purchased)",
            ),
        ]

        # Calculate probability
        churn_probability = sum(risk[0] for risk in risks)
        churn_probability = round(max(0.0, min(1.0, churn_probability)), 4)

        # Select the three highest risk reasons
        ranked_risks = sorted(risks, key=lambda item: item[0], reverse=True)
        reasons = [reason for _, reason in ranked_risks[:3]]

        # Select the top reason category
        if row["share_discount_orders_90d"] >= 0.50:
            top_reason_category = "price"
        elif row["categories_bought_365d"] <= 1:
            top_reason_category = "category"
        else:
            top_reason_category = "recency"

        scores.append(
            {
                "customer_id": row["customer_id"],
                "score_date": score_date,
                "churn_probability": churn_probability,
                "reasons": reasons,
                "top_reason_category": top_reason_category,
                "model_version": model_version,
            }
        )

    return scores