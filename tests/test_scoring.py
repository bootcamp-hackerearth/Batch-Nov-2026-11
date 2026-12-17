"""PY-03 unit tests for churn/scoring.py (F-05, BR-01)."""

from churn.scoring import score_customers

def test_inactive_customers_are_skipped():
    features = [
        {
            "customer_id": "CUST-01",
            "frequency_365d": 0,
            "recency_days": 200,
            "share_discount_orders_90d": 0.5,
            "categories_bought_365d": 1,
            "email_open_rate_90d": 0.1,
            "app_sessions_30d": 1,
        }
    ]

    result = score_customers(features, "2026-11-10")

    assert result == []

def test_active_customers_are_scored():
    features = [
        {
            "customer_id": "CUST-02",
            "frequency_365d": 2,
            "recency_days": 75,
            "share_discount_orders_90d": 0.5,
            "categories_bought_365d": 1,
            "email_open_rate_90d": 0.2,
            "app_sessions_30d": 2,
        }
    ]

    result = score_customers(features, "2026-11-10")

    assert len(result) == 1
    assert result[0]["customer_id"] == "CUST-02"

def test_probability_is_within_bounds():
    features = [
        {
            "customer_id": "CUST-03",
            "frequency_365d": 1,
            "recency_days": 200,
            "share_discount_orders_90d": 1.0,
            "categories_bought_365d": 1,
            "email_open_rate_90d": 0.0,
            "app_sessions_30d": 0,
        }
    ]

    result = score_customers(features, "2026-11-10")

    assert 0.0 <= result[0]["churn_probability"] <= 1.0

def test_exactly_three_non_empty_reasons():
    features = [
        {
            "customer_id": "CUST-04",
            "frequency_365d": 3,
            "recency_days": 40,
            "share_discount_orders_90d": 0.2,
            "categories_bought_365d": 3,
            "email_open_rate_90d": 0.5,
            "app_sessions_30d": 5,
        }
    ]

    result = score_customers(features, "2026-11-10")

    assert len(result[0]["reasons"]) == 3
    assert all(isinstance(reason, str) and reason.strip() for reason in result[0]["reasons"])

def test_top_reason_category():
    features = [
        {
            "customer_id": "CUST-05",
            "frequency_365d": 2,
            "recency_days": 75,
            "share_discount_orders_90d": 0.5,
            "categories_bought_365d": 1,
            "email_open_rate_90d": 0.2,
            "app_sessions_30d": 2,
        }
    ]

    result = score_customers(features, "2026-11-10")

    assert result[0]["top_reason_category"] == "price"

def test_output_fields():
    features = [
        {
            "customer_id": "CUST-06",
            "frequency_365d": 2,
            "recency_days": 75,
            "share_discount_orders_90d": 0.2,
            "categories_bought_365d": 2,
            "email_open_rate_90d": 0.2,
            "app_sessions_30d": 2,
        }
    ]

    result = score_customers(features, "2026-11-10", "test_model")

    assert result[0]["score_date"] == "2026-11-10"
    assert result[0]["model_version"] == "test_model"