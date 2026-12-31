import pandas as pd
import pytest

from churn_prediction_retention_workflow.features.feature_engineering import (
    calculate_customer_features,
)


def test_days_between_last_two_purchases():
    transactions = pd.DataFrame({
        "customer_id": ["C001", "C001", "C001"],
        "purchase_date": [
            "2025-01-01",
            "2025-01-10",
            "2025-01-20",
        ],
        "amount": [100.0, 200.0, 300.0],
        "category": ["Electronics", "Fashion", "Electronics"],
        "discount_used": [False, True, False],
    })

    result = calculate_customer_features(
        transactions,
        snapshot_date="2025-01-21",
    )

    customer = result.set_index("customer_id").loc["C001"]

    assert customer["days_between_last_two_purchases"] == 10


def test_days_between_purchases_when_only_one_purchase():
    transactions = pd.DataFrame({
        "customer_id": ["C001"],
        "purchase_date": ["2025-01-10"],
        "amount": [100.0],
        "category": ["Electronics"],
        "discount_used": [False],
    })

    result = calculate_customer_features(
        transactions,
        snapshot_date="2025-01-21",
    )

    customer = result.set_index("customer_id").loc["C001"]

    assert pd.isna(
        customer["days_between_last_two_purchases"]
    )


def test_categories_bought_365d_counts_unique_categories():
    transactions = pd.DataFrame({
        "customer_id": ["C001", "C001", "C001", "C001"],
        "purchase_date": [
            "2025-01-01",
            "2025-01-05",
            "2025-01-10",
            "2025-01-15",
        ],
        "amount": [100.0, 200.0, 150.0, 300.0],
        "category": [
            "Electronics",
            "Fashion",
            "Electronics",
            "Groceries",
        ],
        "discount_used": [False, True, False, True],
    })

    result = calculate_customer_features(
        transactions,
        snapshot_date="2025-01-20",
    )

    customer = result.set_index("customer_id").loc["C001"]

    assert customer["categories_bought_365d"] == 3
    
def test_app_sessions_30d_sums_actual_sessions():
    transactions = pd.DataFrame({
        "customer_id": ["C001"],
        "purchase_date": ["2025-01-15"],
        "amount": [100.0],
        "category": ["Electronics"],
        "discount_used": [False],
    })

    app_sessions = pd.DataFrame({
        "customer_id": ["C001", "C001", "C001"],
        "session_date": [
            "2025-01-05",
            "2025-01-10",
            "2025-01-15",
        ],
        "sessions": [3, 5, 2],
    })

    result = calculate_customer_features(
        transactions,
        snapshot_date="2025-01-20",
        app_sessions=app_sessions,
    )

    customer = result.set_index("customer_id").loc["C001"]

    assert customer["app_sessions_30d"] == 10