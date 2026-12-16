def predict_churn(recency_days, frequency_365d):
    return recency_days > 60 and frequency_365d <= 2


def test_baseline_rule():
    assert predict_churn(75, 2) is True