
from datetime import date
from features.features import SnapshotFeature, Score


def test_snapshot_feature():
    customer = SnapshotFeature(
        customer_id="C101",
        snapshot_date=date(2026, 12, 1),
        recency_days=45,
        frequency_365d=8,
        monetary_365d=15000.0,
        avg_basket_365d=1875.0,
        share_discount_orders_90d=0.25,
        email_open_rate_90d=0.60,
        app_sessions_30d=12,
        loyalty_points_balance=500.0,
        label_churn=0
    )

    assert customer.customer_id == "C101"
    assert customer.recency_days == 45
    assert customer.label_churn == 0


def test_score():
    score = Score(
        customer_id="C101",
        score_date=date(2026, 12, 1),
        churn_probability=0.75,
        reason_1="High recency",
        reason_2="Low purchase frequency",
        reason_3="Low app activity",
        model_version="v1"
    )

    assert score.customer_id == "C101"
    assert score.churn_probability == 0.75
    assert score.model_version == "v1"

def test_future_transaction_data_raises_error():
    import pandas as pd
    import pytest
    from features.features import calculate_basic_features

    transactions = pd.DataFrame({
        "purchase_date": pd.to_datetime(["2025-07-01"]),
        "amount": [500],
        "discount_used": [0],
        "category": ["Electronics"]
    })

    with pytest.raises(ValueError, match="Future-dated data"):
        calculate_basic_features(
            transactions,
            pd.Timestamp("2025-06-01")
        )


def test_future_email_data_raises_error():
    import pandas as pd
    import pytest
    from features.features import calculate_basic_features

    transactions = pd.DataFrame({
        "purchase_date": pd.to_datetime(["2025-05-01"]),
        "amount": [500],
        "discount_used": [0],
        "category": ["Electronics"]
    })

    email_activity = pd.DataFrame({
        "email_date": pd.to_datetime(["2025-07-01"]),
        "opened": [1]
    })

    with pytest.raises(ValueError, match="Future-dated data"):
        calculate_basic_features(
            transactions,
            pd.Timestamp("2025-06-01"),
            email_activity=email_activity
        )

def test_future_app_data_raises_error():
    import pandas as pd
    import pytest
    from features.features import calculate_basic_features

    transactions = pd.DataFrame({
        "purchase_date": pd.to_datetime(["2025-05-01"]),
        "amount": [500],
        "discount_used": [0],
        "category": ["Electronics"]
    })

    app_activity = pd.DataFrame({
        "session_date": pd.to_datetime(["2025-07-01"])
    })

    with pytest.raises(ValueError, match="Future-dated data"):
        calculate_basic_features(
            transactions,
            pd.Timestamp("2025-06-01"),
            app_activity=app_activity
        )


def test_future_loyalty_data_raises_error():
    import pandas as pd
    import pytest
    from features.features import calculate_basic_features

    transactions = pd.DataFrame({
        "purchase_date": pd.to_datetime(["2025-05-01"]),
        "amount": [500],
        "discount_used": [0],
        "category": ["Electronics"]
    })

    loyalty_points = pd.DataFrame({
        "record_date": pd.to_datetime(["2025-07-01"]),
        "loyalty_points_balance": [100]
    })

    with pytest.raises(ValueError, match="Future-dated data"):
        calculate_basic_features(
            transactions,
            pd.Timestamp("2025-06-01"),
            loyalty_points=loyalty_points
        )