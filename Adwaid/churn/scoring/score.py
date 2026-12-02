def score_customer(
    customer_id: str,
    frequency_365d: int,
    recency_days: int,
    share_discount_orders_90d: float = 0.0,
) -> dict[str, object] | None:
    if frequency_365d < 1:
        return None

    prob = min(0.99, round((recency_days / 120.0) * 0.7 + share_discount_orders_90d * 0.3, 4))
    reasons = [
        f"recency is {recency_days} days",
        f"purchase frequency is {frequency_365d}",
        f"discount share is {share_discount_orders_90d}",
    ][:3]

    return {
        "customer_id": customer_id,
        "churn_probability": prob,
        "top_reasons": reasons,
    }


if __name__ == "__main__":
    print(score_customer("C001", frequency_365d=2, recency_days=75, share_discount_orders_90d=0.4))