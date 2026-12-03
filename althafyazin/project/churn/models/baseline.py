def predict_baseline(recency_days, frequency_365d):

    return recency_days > 60 and frequency_365d <= 2