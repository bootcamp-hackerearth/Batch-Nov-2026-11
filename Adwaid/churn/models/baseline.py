def predict_churn(recency_days, frequency_365d):
    return recency_days > 60 and frequency_365d <= 2