from churn.scoring.score import score_customers


# Simulated customer records
customers = [
    {
        "customer_id": "C001",
        "recency_days": 75,
        "frequency_365d": 2,
        "share_discount_orders_90d": 0.6,
        "email_open_rate_90d": 0.1,
        "app_sessions_30d": 0,
    },
    {
        "customer_id": "C002",
        "recency_days": 30,
        "frequency_365d": 5,
        "share_discount_orders_90d": 0.2,
        "email_open_rate_90d": 0.8,
        "app_sessions_30d": 4,
    },
    {
        "customer_id": "C003",
        "recency_days": 400,
        "frequency_365d": 0,
        "share_discount_orders_90d": 0.0,
        "email_open_rate_90d": 0.0,
        "app_sessions_30d": 0,
    },
]

scores = score_customers(customers, "2026-12-03")

print("SIMULATED CHURN SCORING DEMO")
print("-" * 60)

for score in scores:
    print(f"\nCustomer ID: {score.customer_id}")
    print(f"Churn Probability: {score.churn_probability}")
    print("Top Reasons:")
    print(f"1. {score.reason_1}")
    print(f"2. {score.reason_2}")
    print(f"3. {score.reason_3}")
    print(f"Model Version: {score.model_version}")