import pandas as pd


def predict_baseline_churn(customers: pd.DataFrame) -> pd.DataFrame:

    # Check whether required columns exist
    required_columns = {"customer_id", "recency_days", "frequency_365d"}

    missing_columns = required_columns - set(customers.columns)

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    # Work on a copy of the original dataset
    results = customers.copy()

    # Apply baseline churn prediction rules
    results["baseline_churn_prediction"] = (
        (results["recency_days"] > 60) &
        (results["frequency_365d"] <= 2)
    )

    return results
    