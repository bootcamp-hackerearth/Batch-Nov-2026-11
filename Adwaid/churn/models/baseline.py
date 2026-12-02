def predict_baseline_churn(recency_days: int, frequency_365d: int) -> int:
    if recency_days > 60 and frequency_365d <= 2:
        return 1
    return 0


if __name__ == "__main__":
    print("Baseline:", predict_baseline_churn(recency_days=75, frequency_365d=2))