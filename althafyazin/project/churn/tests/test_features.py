import pandas as pd

from churn.features.features import calculate_customer_features


def test_calculate_customer_features():
    snapshot_date = pd.Timestamp("2026-01-01")

    transactions = pd.DataFrame([
        ["C101", "2025-12-20", 100, True, "Electronics"],
        ["C101", "2025-11-20", 200, False, "Clothing"],
        ["C101", "2025-10-01", 300, True, "Electronics"],
        ["C101", "2026-01-06", 999, True, "Food"],
        ["C101", "2024-12-31", 1000, False, "Furniture"],
    ], columns=[
        "customer_id", "purchase_date", "amount",
        "discount_used", "category"
    ])

    emails = pd.DataFrame([
        ["C101", "2025-12-10", True],
        ["C101", "2025-12-15", False],
        ["C101", "2026-01-06", True],
    ], columns=["customer_id", "event_date", "opened"])

    sessions = pd.DataFrame([
        ["C101", "2025-12-05"],
        ["C101", "2025-12-30"],
        ["C101", "2026-01-06"],
    ], columns=["customer_id", "session_date"])

    loyalty = pd.DataFrame([
        ["C101", "2025-12-15", 50],
        ["C101", "2026-01-06", 999],
    ], columns=["customer_id", "record_date", "points_balance"])

    for df, column in [
        (transactions, "purchase_date"),
        (emails, "event_date"),
        (sessions, "session_date"),
        (loyalty, "record_date"),
    ]:
        df[column] = pd.to_datetime(df[column])

    result = calculate_customer_features(
        "C101", snapshot_date,
        transactions, emails, sessions, loyalty
    )

    assert result.recency_days == 12
    assert result.frequency_365d == 3
    assert result.monetary_365d == 600
    assert result.avg_basket_365d == 200
    assert result.days_between_last_two_purchases == 30
    assert result.share_discount_orders_90d == 0.5
    assert result.categories_bought_365d == 2
    assert result.email_open_rate_90d == 0.5
    assert result.app_sessions_30d == 2
    assert result.loyalty_points_balance == 50

def test_customer_with_no_purchase_history():
    snapshot_date = pd.Timestamp("2026-01-01")

    transactions = pd.DataFrame(columns=[
        "customer_id", "purchase_date", "amount",
        "discount_used", "category"
    ])
    emails = pd.DataFrame(columns=[
        "customer_id", "event_date", "opened"
    ])
    sessions = pd.DataFrame(columns=[
        "customer_id", "session_date"
    ])
    loyalty = pd.DataFrame(columns=[
        "customer_id", "record_date", "points_balance"
    ])

    result = calculate_customer_features(
        "C102", snapshot_date,
        transactions, emails, sessions, loyalty
    )

    assert result.recency_days is None
    assert result.frequency_365d == 0
    assert result.monetary_365d == 0
    assert result.avg_basket_365d == 0
    assert result.days_between_last_two_purchases is None
    assert result.share_discount_orders_90d == 0
    assert result.categories_bought_365d == 0
    assert result.email_open_rate_90d == 0
    assert result.app_sessions_30d == 0
    assert result.loyalty_points_balance is None

def test_customer_with_only_one_purchase():
    snapshot_date = pd.Timestamp("2026-01-01")

    transactions = pd.DataFrame(
        [["C103", "2025-12-20", 500, True, "Electronics"]],
        columns=[
            "customer_id", "purchase_date", "amount",
            "discount_used", "category"
        ]
    )
    transactions["purchase_date"] = pd.to_datetime(
        transactions["purchase_date"]
    )

    emails = pd.DataFrame(columns=[
        "customer_id", "event_date", "opened"
    ])
    sessions = pd.DataFrame(columns=[
        "customer_id", "session_date"
    ])
    loyalty = pd.DataFrame(columns=[
        "customer_id", "record_date", "points_balance"
    ])

    result = calculate_customer_features(
        "C103", snapshot_date,
        transactions, emails, sessions, loyalty
    )

    assert result.recency_days == 12
    assert result.frequency_365d == 1
    assert result.monetary_365d == 500
    assert result.avg_basket_365d == 500
    assert result.days_between_last_two_purchases is None


def test_future_purchase_does_not_affect_features():
    snapshot_date = pd.Timestamp("2026-01-01")

    transactions = pd.DataFrame([
        ["C104", "2025-12-20", 100, False, "Food"],
        ["C104", "2026-01-06", 999, True, "Electronics"],
    ], columns=[
        "customer_id", "purchase_date", "amount",
        "discount_used", "category"
    ])

    transactions["purchase_date"] = pd.to_datetime(
        transactions["purchase_date"]
    )

    emails = pd.DataFrame(columns=[
        "customer_id", "event_date", "opened"
    ])
    sessions = pd.DataFrame(columns=[
        "customer_id", "session_date"
    ])
    loyalty = pd.DataFrame(columns=[
        "customer_id", "record_date", "points_balance"
    ])

    result = calculate_customer_features(
        "C104", snapshot_date,
        transactions, emails, sessions, loyalty
    )

    assert result.frequency_365d == 1
    assert result.monetary_365d == 100
    assert result.categories_bought_365d == 1
    assert result.recency_days == 12


def test_days_between_purchases_uses_full_history():
    snapshot_date = pd.Timestamp("2026-01-01")

    transactions = pd.DataFrame([
        ["C105", "2024-11-20", 100, False, "Food"],
        ["C105", "2025-12-25", 200, True, "Electronics"],
    ], columns=[
        "customer_id", "purchase_date", "amount",
        "discount_used", "category"
    ])

    transactions["purchase_date"] = pd.to_datetime(
        transactions["purchase_date"]
    )

    emails = pd.DataFrame(columns=[
        "customer_id", "event_date", "opened"
    ])

    sessions = pd.DataFrame(columns=[
        "customer_id", "session_date"
    ])

    loyalty = pd.DataFrame(columns=[
        "customer_id", "record_date", "points_balance"
    ])

    result = calculate_customer_features(
        "C105",
        snapshot_date,
        transactions,
        emails,
        sessions,
        loyalty
    )

    assert result.frequency_365d == 1
    assert result.recency_days == 7
    assert result.days_between_last_two_purchases == 400



def test_app_sessions_30d_sums_monthly_session_counts():
    snapshot_date = pd.Timestamp("2026-01-01")

    transactions = pd.DataFrame([
        ["C106", "2025-12-20", 100, 0, "Electronics"]
    ], columns=[
        "customer_id", "purchase_date", "amount",
        "discount_used", "category"
    ])

    emails = pd.DataFrame(columns=[
        "customer_id", "event_date", "opened"
    ])

    sessions = pd.DataFrame([
        ["C106", "2025-12-05", 3],
        ["C106", "2025-12-20", 5],
        ["C106", "2026-01-06", 10],
    ], columns=[
        "customer_id", "session_date", "sessions"
    ])

    loyalty = pd.DataFrame(columns=[
        "customer_id", "record_date", "points_balance"
    ])

    transactions["purchase_date"] = pd.to_datetime(
        transactions["purchase_date"]
    )
    sessions["session_date"] = pd.to_datetime(
        sessions["session_date"]
    )

    result = calculate_customer_features(
        "C106",
        snapshot_date,
        transactions,
        emails,
        sessions,
        loyalty
    )

    # Only the first two records are within the previous 30 days.
    # The third record is after the snapshot date.
    assert result.app_sessions_30d == 8
