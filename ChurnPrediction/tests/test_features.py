
import pandas as pd
import pytest

from features.features import prepare_features, generate_customer_batches


def sample_data(rows=1):
    return pd.DataFrame({
        "customer_id": [f"CUST{i:04}" for i in range(rows)],
        "snapshot_date": ["2025-01-01"] * rows,
        "recency_days": [30] * rows,
        "frequency_365d": [5] * rows,
        "monetary_365d": [5000] * rows,
        "avg_basket_365d": [1000] * rows,
        "days_between_last_two_purchases": [20] * rows,
        "share_discount_orders_90d": [0.2] * rows,
        "categories_bought_365d": [3] * rows,
        "email_open_rate_90d": [0.5] * rows,
        "app_sessions_30d": [10] * rows,
        "loyalty_points_balance": [500] * rows,
        "customer_value_band": ["Gold"] * rows,
        "twelve_month_spend": [8000] * rows,
    })


def test_prepare_features_with_valid_data():
    result = prepare_features(sample_data())
    assert len(result) == 1
    assert "customer_id" in result.columns


def test_prepare_features_missing_column():
    with pytest.raises(ValueError):
        prepare_features(pd.DataFrame({"customer_id": ["CUST0001"]}))


def test_prepare_features_preserves_original_data():
    data = sample_data()
    result = prepare_features(data)

    assert "label_churn" not in result.columns
    assert len(result) == len(data)


def test_prepare_features_returns_copy():
    data = sample_data(0)
    assert prepare_features(data) is not data


# Batch generator tests

def test_generate_customer_batches():
    data = sample_data(5)
    batches = list(generate_customer_batches(data, batch_size=2))

    assert [len(batch) for batch in batches] == [2, 2, 1]


def test_batch_generator_preserves_all_customers():
    data = sample_data(5)
    batches = list(generate_customer_batches(data, batch_size=2))

    customer_ids = [
        customer
        for batch in batches
        for customer in batch["customer_id"]
    ]

    assert customer_ids == data["customer_id"].tolist()


def test_batch_generator_with_empty_data():
    data = sample_data(0)
    batches = list(generate_customer_batches(data, batch_size=2))

    assert batches == []