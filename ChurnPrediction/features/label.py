import pandas as pd
from config import CHURN_DAYS


# custom exception
class DataValidationError(Exception):
    """Raised when customer data is invalid or incomplete."""

def create_churn_labels(data: pd.DataFrame) -> pd.DataFrame:
    """Create demo churn labels using customer recency and frequency."""

    required_columns = ["recency_days", "frequency_365d"]

    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise DataValidationError(
            f"Missing required columns: {missing_columns}"
        )

    result = data.copy()

    result["label_churn"] = (
        (result["recency_days"] > CHURN_DAYS)
        & (result["frequency_365d"] >= 1)
    ).astype(int)

    return result