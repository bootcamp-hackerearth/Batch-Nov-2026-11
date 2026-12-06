"""Unit tests for Day 9: BaselineChurnModel, LightGBMChurnClassifier, Book, and BankAccount."""

import pytest

from churn.features.snapshot_feature import SnapshotFeature
from churn.models import (
    BaselineChurnModel,
    LightGBMChurnClassifier,
    ModelRegistry,
    time_split_snapshots,
)
from practice_day9.bank_account import BankAccount
from practice_day9.book_demo import Book


def _make_snapshot(
    customer_id: str,
    snapshot_date: str,
    recency_days: int,
    frequency_365d: int,
    monetary_365d: float,
    email_open_rate_90d: float,
    app_sessions_30d: int,
    label_churn: int,
) -> SnapshotFeature:
    return SnapshotFeature(
        customer_id=customer_id,
        snapshot_date=snapshot_date,
        recency_days=recency_days,
        frequency_365d=frequency_365d,
        monetary_365d=monetary_365d,
        avg_basket_365d=monetary_365d / max(1, frequency_365d),
        share_discount_orders_90d=0.25,
        email_open_rate_90d=email_open_rate_90d,
        app_sessions_30d=app_sessions_30d,
        loyalty_points_balance=200,
        label_churn=label_churn,
    )


def test_baseline_churn_model_boundaries() -> None:
    model = BaselineChurnModel()

    # recency_days=60 is NOT > 60 -> 0
    assert model.predict_one({"recency_days": 60, "frequency_365d": 2}) == 0
    # recency_days=61 AND frequency_365d=2 -> 1
    assert model.predict_one({"recency_days": 61, "frequency_365d": 2}) == 1
    # frequency_365d=3 is NOT <= 2 -> 0
    assert model.predict_one({"recency_days": 61, "frequency_365d": 3}) == 0

    batch = [
        _make_snapshot("C1", "2026-08-01", 61, 2, 100.0, 0.1, 0, 1),
        _make_snapshot("C2", "2026-08-01", 60, 2, 100.0, 0.5, 4, 0),
        _make_snapshot("C3", "2026-08-01", 75, 3, 200.0, 0.4, 3, 0),
    ]
    assert model.predict(batch) == [1, 0, 0]
    assert model.predict_proba(batch) == [0.85, 0.15, 0.15]


def test_lightgbm_classifier_fit_predict_and_r03_lift() -> None:
    # Build synthetic dataset where recency/frequency alone mislead the baseline
    # (low-engagement recent customers churn, high-engagement inactive customers stay).
    records: list[SnapshotFeature] = []
    for i in range(30):
        dt = "2026-07-15" if i < 20 else "2026-09-15"
        if i % 3 == 0:
            # True churners with low email/app engagement, but recency <= 60 so baseline misses them
            records.append(_make_snapshot(f"CUST-{i:03d}", dt, 45, 4, 120.0, 0.02, 0, 1))
        elif i % 3 == 1:
            # Retained customers with recency > 60 & freq <= 2 so baseline false-positives them
            records.append(_make_snapshot(f"CUST-{i:03d}", dt, 75, 2, 950.0, 0.85, 9, 0))
        else:
            # Retained active customers
            records.append(_make_snapshot(f"CUST-{i:03d}", dt, 15, 8, 800.0, 0.70, 8, 0))

    train, _, test = time_split_snapshots(records, train_cutoff="2026-08-31")
    assert len(train) == 20
    assert len(test) == 10

    clf = LightGBMChurnClassifier(model_version="v1.0.0")
    with pytest.raises(RuntimeError):
        clf.predict_proba(test)

    clf.fit(train)
    probs = clf.predict_proba(test)
    preds = clf.predict(test, threshold=0.60)
    assert len(probs) == len(test)
    assert all(0.0 <= p <= 1.0 for p in probs)
    assert all(p in (0, 1) for p in preds)

    baseline = BaselineChurnModel()
    eval_result = clf.evaluate_against_baseline(test, baseline=baseline, min_lift=0.10)
    assert eval_result["passed_r03"] is True
    assert eval_result["lift"] >= 0.10

    entry = clf.to_registry_entry(test, auc_test=0.88)
    assert isinstance(entry, ModelRegistry)
    assert entry.model_version == "v1.0.0"
    assert entry.precision_top_decile == pytest.approx(eval_result["model_top_decile_precision"])


def test_practice_day9_book() -> None:
    initial_count = Book.book_count
    assert Book.is_valid_year(1450) is True
    assert Book.is_valid_year(2026) is True

    b1 = Book("Python Tricks", "Dan Bader", 2017)
    b2 = Book.from_string("Fluent Python|Luciano Ramalho|2022")
    assert Book.book_count == initial_count + 2
    assert b1.title == "Python Tricks"
    assert b2.author == "Luciano Ramalho"
    assert b2.year == 2022

    with pytest.raises(ValueError):
        Book.is_valid_year(1449)
    with pytest.raises(ValueError):
        Book.is_valid_year(2027)
    with pytest.raises(ValueError):
        Book.from_string("Invalid|Format")


def test_practice_day9_bank_account() -> None:
    acct = BankAccount("Edwin", 200.0)
    assert acct.deposit(50.0) == 250.0
    assert acct.withdraw(100.0) == 150.0
    assert len(acct.history) == 3

    with pytest.raises(ValueError):
        acct.withdraw(200.0)
    with pytest.raises(ValueError):
        acct.deposit(0.0)
    with pytest.raises(ValueError):
        acct.withdraw(-5.0)
