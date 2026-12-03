import pandas as pd

from churn.models.baseline import predict_baseline


# Simulated customer data for demonstration
customers = pd.DataFrame([
    {"customer_id": "C001", "recency_days": 75, "frequency_365d": 2},
    {"customer_id": "C002", "recency_days": 30, "frequency_365d": 5},
    {"customer_id": "C003", "recency_days": 90, "frequency_365d": 1},
    {"customer_id": "C004", "recency_days": 60, "frequency_365d": 2},
    {"customer_id": "C005", "recency_days": 45, "frequency_365d": 1},
])


# Apply the baseline prediction rule
customers["predicted_churn"] = customers.apply(
    lambda row: predict_baseline(
        row["recency_days"],
        row["frequency_365d"]
    ),
    axis=1
)

print("Baseline Churn Prediction Demo")
print(customers.to_string(index=False))