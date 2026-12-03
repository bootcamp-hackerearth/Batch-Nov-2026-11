from datetime import date, timedelta

from churn.features.label import calculate_churn_label


def test_customer_with_no_purchase_after_snapshot_is_churned():
    snapshot = date(2026, 1, 1)
    purchases = [snapshot - timedelta(days=100)]

    assert calculate_churn_label(purchases, snapshot) is True


def test_customer_with_purchase_after_snapshot_is_not_churned():
    snapshot = date(2026, 1, 1)
    purchases = [
        snapshot - timedelta(days=100),
        snapshot + timedelta(days=30)
    ]

    assert calculate_churn_label(purchases, snapshot) is False


def test_customer_without_purchase_in_previous_365_days_is_not_churned():
    snapshot = date(2026, 1, 1)
    purchases = [snapshot - timedelta(days=400)]

    assert calculate_churn_label(purchases, snapshot) is False


def test_customer_with_no_purchase_history_is_not_churned():
    snapshot = date(2026, 1, 1)

    assert calculate_churn_label([], snapshot) is False