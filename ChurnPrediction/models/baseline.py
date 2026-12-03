import pandas as pd

def predict_baseline(data: pd.DataFrame) -> pd.DataFrame:
    """
    Predict churn using the baseline rule.

    Churn = 1 when:
    recency_days > 60 AND frequency_365d <= 2

    Otherwise, churn = 0.
    """

    result = data.copy()

    result["baseline_prediction"] = (
        (result["recency_days"] > 60) &
        (result["frequency_365d"] <= 2)
    ).astype(int)

    return result
