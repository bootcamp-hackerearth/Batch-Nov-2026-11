def predict_baseline_churn(recency_days: int, frequency_365d: int = 1) -> float:
    if recency_days > 60 and frequency_365d <= 2:
        return 1.0
    raw_score = (recency_days / 180.0) * (1.0 / max(1, frequency_365d))
    clamped = min(1.0, max(0.0, raw_score))
    return round(clamped, 4)