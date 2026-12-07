from dataclasses import dataclass
from datetime import date
from typing import Optional
import pandas as pd

@dataclass
class SnapshotFeature:
    """Store feature details for one customer snapshot."""

    customer_id: str
    snapshot_date: date
    recency_days: int
    frequency_365d: int
    monetary_365d: float
    avg_basket_365d: float
    days_between_last_two_purchases: Optional[int]
    share_discount_orders_90d: float
    categories_bought_365d: int
    email_open_rate_90d: float
    app_sessions_30d: int
    loyalty_points_balance: float
    label_churn: Optional[int]


REQUIRED_COLUMNS = [
    "customer_id",
    "snapshot_date",
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "days_between_last_two_purchases",
    "share_discount_orders_90d",
    "categories_bought_365d",
    "email_open_rate_90d",
    "app_sessions_30d",
    "loyalty_points_balance",
    "customer_value_band",
    "twelve_month_spend",
]

# type hints
def prepare_features(data: pd.DataFrame) -> pd.DataFrame:
    """Validate customer data and return a copy."""

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    return data.copy()

# generator
def generate_customer_batches(
    data: pd.DataFrame,
    batch_size: int = 10,
):
    """Yield customer records in smaller batches."""
    if batch_size <= 0:
        raise ValueError("Batch size must be greater than zero")

    for start in range(0, len(data), batch_size):
        yield data.iloc[start:start + batch_size].copy()