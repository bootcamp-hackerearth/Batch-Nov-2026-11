import pytest
from datetime import date
from features.label import calculate_churn_label


def test_customer_is_churned():
    result = calculate_churn_label(
        purchase_dates=[date(2025, 1, 10)],
        snapshot_date=date(2025, 6, 1),
        data_end_date=date(2025, 9, 1)
    )
    assert result == 1


def test_customer_is_not_churned():
    result = calculate_churn_label(
        purchase_dates=[
            date(2025, 1, 10),
            date(2025, 7, 1)
        ],
        snapshot_date=date(2025, 6, 1),
        data_end_date=date(2025, 9, 1)
    )
    assert result == 0


def test_insufficient_future_data():
    result = calculate_churn_label(
        purchase_dates=[date(2025, 1, 10)],
        snapshot_date=date(2025, 6, 1),
        data_end_date=date(2025, 7, 1)
    )
    assert result is None


def test_no_purchase_in_previous_365_days():
    result = calculate_churn_label(
        purchase_dates=[],
        snapshot_date=date(2025, 6, 1),
        data_end_date=date(2025, 9, 1)
    )
    assert result is None

def test_purchase_on_snapshot_date_counts_as_previous_purchase():
    result = calculate_churn_label(
        purchase_dates=[date(2025, 6, 1)],
        snapshot_date=date(2025, 6, 1),
        data_end_date=date(2025, 9, 1)
    )
    assert result == 1