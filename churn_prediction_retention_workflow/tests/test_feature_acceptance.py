import pandas as pd
import pytest

from churn_prediction_retention_workflow.features.churn_label import (
    calculate_churn_label,
)
from churn_prediction_retention_workflow.features.feature_engineering import (
    calculate_customer_features,
)


def test_t01_churn_label_rule():
    """A customer with no purchase in the next 90 days is churned."""

    transactions = pd.DataFrame({
        "customer_id": ["C001", "C002", "C002"],
        "purchase_date": [
            "2024-09-23",  # C001: purchase before snapshot
            "2024-09-23",  # C002: purchase before snapshot
            "2025-01-01",  # C002: purchase within future window
        ],
    })

    # Add a transaction at the end of the observation window
    # to ensure the full 90-day period is available.
    transactions.loc[len(transactions)] = [
        "C003", "2025-03-31"
    ]

    result = calculate_churn_label(
        transactions,
        snapshot_date="2024-12-31",
    )

    labels = result.set_index("customer_id")["label_churn"]

    assert labels["C001"] == True
    assert labels["C002"] == False


def test_t02_future_transactions_are_excluded_from_features():
    """A purchase after the snapshot must not affect features."""

    transactions = pd.DataFrame({
        "customer_id": ["C001", "C001"],
        "purchase_date": [
            "2024-12-22",  # 10 days before snapshot
            "2025-01-06",  # 5 days after snapshot
        ],
        "amount": [100.0, 900.0],
        "category": ["Electronics", "Fashion"],
        "discount_used": [False, True],
    })

    result = calculate_customer_features(
        transactions,
        snapshot_date="2025-01-01",
    )

    customer = result.set_index("customer_id").loc["C001"]

    # Only the historical purchase must be included.
    assert customer["frequency_365d"] == 1
    assert customer["monetary_365d"] == pytest.approx(100.0)
    assert customer["avg_basket_365d"] == pytest.approx(100.0)
    assert customer["recency_days"] == 10
    assert customer["categories_bought_365d"] == 1

