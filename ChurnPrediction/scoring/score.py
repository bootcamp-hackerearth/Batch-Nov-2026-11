from dataclasses import dataclass
from datetime import date
from functools import wraps
from time import perf_counter
import pandas as pd

@dataclass
class Score:
    """Store a customer's churn risk score and reasons."""
    customer_id: str
    score_date: date
    risk_score: float
    reason_1: str
    reason_2: str
    reason_3: str
    model_version: str

class ScoringError(Exception):
    """Raised when customer scoring input is invalid."""

def timing_decorator(func):
    """Measure and display a function's execution time."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = perf_counter()
        result = func(*args, **kwargs)
        end_time = perf_counter()
        print(f"{func.__name__} took {end_time - start_time:.4f} seconds")
        return result
    return wrapper

@timing_decorator
def calculate_risk_score(data: pd.DataFrame) -> pd.DataFrame:
    """Calculate a rule-based churn risk score."""

    required_columns = [
        "recency_days",
        "frequency_365d",
        "email_open_rate_90d",
        "app_sessions_30d",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ScoringError(
            f"Missing scoring columns: {missing_columns}"
        )

    result = data.copy()

    result["risk_score"] = (
        (result["recency_days"] > 60).astype(int) * 0.40
        + (result["frequency_365d"] <= 2).astype(int) * 0.30
        + (result["email_open_rate_90d"] < 0.20).astype(int) * 0.15
        + (result["app_sessions_30d"] < 5).astype(int) * 0.15
    )

    result["risk_score"] = result["risk_score"].round(2)
    return result