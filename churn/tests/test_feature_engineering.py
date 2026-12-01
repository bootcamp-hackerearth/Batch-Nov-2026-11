"""Unit tests for F-01 churn labeling, F-02 features, and Day 8 decorators."""

from churn.features.feature_engineering import compute_churn_label, compute_customer_features
from practice_day8.decorators_lab import make_multiplier


def test_closure_multiplier() -> None:
    double = make_multiplier(2)
    assert double(15) == 30


def test_f01_churn_label_and_ineligible() -> None:
    d = "2026-08-31"
    # Active before D, no purchase in next 90d -> churned (1)
    assert compute_churn_label([{"order_date": "2026-06-01", "amount": 50}], d) == 1
    # Active before D, purchase within 90d after D -> retained (0)
    assert (
        compute_churn_label(
            [{"order_date": "2026-06-01", "amount": 50}, {"order_date": "2026-10-01", "amount": 40}],
            d,
        )
        == 0
    )
    # No purchase in prior 365d -> ineligible (None)
    assert compute_churn_label([{"order_date": "2025-01-01", "amount": 50}], d) is None


def test_f02_features_strictly_no_future_leakage() -> None:
    orders = [
        {"order_date": "2026-05-01", "amount": 100.0, "is_discounted": False},
        {"order_date": "2026-08-01", "amount": 200.0, "is_discounted": True},
        {"order_date": "2026-09-15", "amount": 9999.0, "is_discounted": False},  # after D
    ]
    res = compute_customer_features("cust-09", orders, snapshot_date="2026-08-31")
    snap = res.snapshot

    assert snap.recency_days == 30
    assert snap.frequency_365d == 2
    assert snap.monetary_365d == 300.0
    assert snap.avg_basket_365d == 150.0
    assert snap.share_discount_orders_90d == 1.0
    assert res.days_between_last_two_purchases == 92
    assert snap.label_churn == 0
