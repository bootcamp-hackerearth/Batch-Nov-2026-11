import pandas as pd

from models.baseline import predict_baseline


def test_predict_baseline():
    data = pd.DataFrame({
        "customer_id": ["C001", "C002", "C003", "C004"],
        "recency_days": [75, 30, 90, 60],
        "frequency_365d": [2, 1, 5, 2]
    })

    result = predict_baseline(data)

    assert result["baseline_prediction"].tolist() == [1, 0, 0, 0]


def test_original_data_is_not_modified():
    data = pd.DataFrame({
        "recency_days": [75],
        "frequency_365d": [2]
    })

    predict_baseline(data)

    assert "baseline_prediction" not in data.columns
