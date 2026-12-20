"""PY-01 unit tests for churn/data_features.py (T-01, T-02)."""

from datetime import date, timedelta

from churn.data_features import build_snapshot_features, compute_churn_label

SNAPSHOT = "2026-11-10"
D = date(2026, 11, 10)


def _date_offset(days: int) -> str:
    return (D + timedelta(days=days)).strftime("%Y-%m-%d")


def _customer(cid: str = "C-1") -> dict:
    return {
        "customer_id": cid,
        "name": "Test User",
        "value_band": "Gold",
        "opted_out": False,
        "email_open_rate_90d": 0.12345,
        "app_sessions_30d": 3,
        "loyalty_points_balance": 1500,
    }


def test_t01_churn_label_true_when_no_future_purchase() -> None:
    txns = [
        {
            "transaction_id": "T1",
            "customer_id": "C-1",
            "purchase_date": _date_offset(-100),
            "amount": 500.0,
            "is_discounted": False,
            "category": "Electronics",
        }
    ]
    assert compute_churn_label(txns, "C-1", SNAPSHOT) is True


def test_t01b_churn_label_false_when_retained() -> None:
    txns = [
        {
            "transaction_id": "T1",
            "customer_id": "C-1",
            "purchase_date": _date_offset(-50),
            "amount": 500.0,
            "is_discounted": False,
            "category": "Home",
        },
        {
            "transaction_id": "T2",
            "customer_id": "C-1",
            "purchase_date": _date_offset(30),
            "amount": 300.0,
            "is_discounted": True,
            "category": "Fashion",
        },
    ]
    assert compute_churn_label(txns, "C-1", SNAPSHOT) is False


def test_inactive_customer_returns_none_and_is_skipped() -> None:
    txns = [
        {
            "transaction_id": "T-OLD",
            "customer_id": "C-1",
            "purchase_date": _date_offset(-400),
            "amount": 1000.0,
            "is_discounted": False,
            "category": "Grocery",
        }
    ]
    assert compute_churn_label(txns, "C-1", SNAPSHOT) is None
    assert build_snapshot_features([_customer("C-1")], txns, SNAPSHOT) == []


def test_t02_no_leakage_excludes_future_transactions() -> None:
    txns = [
        {
            "transaction_id": "T1",
            "customer_id": "C-1",
            "purchase_date": _date_offset(-20),
            "amount": 1000.0,
            "is_discounted": True,
            "category": "Electronics",
        },
        {
            "transaction_id": "T2",
            "customer_id": "C-1",
            "purchase_date": _date_offset(-10),
            "amount": 2000.0,
            "is_discounted": False,
            "category": "Home",
        },
        # Future transaction (+5 days after snapshot) MUST be excluded from features
        {
            "transaction_id": "T-FUTURE",
            "customer_id": "C-1",
            "purchase_date": _date_offset(5),
            "amount": 99999.0,
            "is_discounted": True,
            "category": "Luxury",
        },
    ]
    rows = build_snapshot_features([_customer("C-1")], txns, SNAPSHOT)
    assert len(rows) == 1
    row = rows[0]
    assert row["frequency_365d"] == 2
    assert row["monetary_365d"] == 3000.0
    assert row["avg_basket_365d"] == 1500.0
    assert row["recency_days"] == 10
    assert row["days_between_last_two_purchases"] == 10
    assert row["categories_bought_365d"] == 2
    assert row["share_discount_orders_90d"] == 0.5
    assert row["label_churn"] is False


def test_single_purchase_and_zero_90d_orders() -> None:
    txns = [
        {
            "transaction_id": "T1",
            "customer_id": "C-1",
            "purchase_date": _date_offset(-120),
            "amount": 750.0,
            "is_discounted": True,
            "category": "Beauty",
        }
    ]
    rows = build_snapshot_features([_customer("C-1")], txns, SNAPSHOT)
    assert len(rows) == 1
    row = rows[0]
    assert row["days_between_last_two_purchases"] is None
    assert row["share_discount_orders_90d"] == 0.0
    assert row["email_open_rate_90d"] == 0.1235


def test_output_schema_contains_all_13_locked_keys() -> None:
    txns = [
        {
            "transaction_id": "T1",
            "customer_id": "C-1",
            "purchase_date": _date_offset(-15),
            "amount": 400.0,
            "is_discounted": False,
            "category": "Books",
        }
    ]
    rows = build_snapshot_features([_customer("C-1")], txns, SNAPSHOT)
    expected_keys = {
        "customer_id",
        "snapshot_date",
        "recency_days",
        "frequency_365d",
        "monetary_365d",
        "avg_basket_365d",
        "days_between_last_two_purchases",
        "share_discount_orders_90d",
        "categories_bought_365d",
        "email_open_rate_90d",
        "app_sessions_30d",
        "loyalty_points_balance",
        "label_churn",
    }
    assert set(rows[0].keys()) == expected_keys
