import pandas as pd
import pytest
from features.features import calculate_basic_features

def test_calculate_basic_features():

    transactions = pd.read_csv(
        "data/transactions.csv",
        parse_dates=["purchase_date"]
    )

    email_activity = pd.read_csv(
        "data/email_activity.csv",
        parse_dates=["email_date"]
    )

    app_activity = pd.read_csv(
        "data/app_activity.csv",
        parse_dates=["session_date"]
    )

    loyalty_points = pd.read_csv(
        "data/loyalty_points.csv",
        parse_dates=["record_date"]
    )

    snapshot_date = pd.Timestamp("2025-06-15")

    result = calculate_basic_features(
        transactions[transactions["customer_id"] == "C001"],
        snapshot_date,
        email_activity[email_activity["customer_id"] == "C001"],
        app_activity[app_activity["customer_id"] == "C001"],
        loyalty_points[loyalty_points["customer_id"] == "C001"]
    )

    assert result["recency_days"] == 5
    assert result["frequency_365d"] == 4
    assert result["monetary_365d"] == 2300
    assert result["avg_basket_365d"] == 575
    assert result["days_between_last_two_purchases"] == 21
    assert result["share_discount_orders_90d"] == pytest.approx(0.5)
    assert result["categories_bought_365d"] == 3
    assert result["email_open_rate_90d"] == pytest.approx(0.60)
    assert result["app_sessions_30d"] == 5
    assert result["loyalty_points_balance"] == 250


def test_no_transactions_in_last_365_days():

    transactions = pd.DataFrame({
        "purchase_date": pd.to_datetime(["2023-01-01"]),
        "amount": [500]
    })

    result = calculate_basic_features(
        transactions,
        pd.Timestamp("2025-06-15")
    )

    assert result is None