def predict_baseline_churn(recency_days: int | None, frequency_365d: int) -> float:
    if recency_days is None:
        return 0.5
    recency_factor = min(recency_days / 180.0, 1.0) * 0.7
    frequency_factor = max(0.0, 1.0 - (min(frequency_365d, 10) / 10.0)) * 0.3
    score = recency_factor + frequency_factor
    return round(min(1.0, max(0.0, score)), 4)


if __name__ == "__main__":
    sample_inputs = [
        (15, 8),
        (120, 2),
        (200, 1),
        (None, 0),
    ]
    for rec, freq in sample_inputs:
        print(f"recency={rec}, freq={freq} -> score={predict_baseline_churn(rec, freq)}")
        
        
        
        