from churn.scoring.score import score_customers


def test_scores_active_customers():
    customers = [
        {
            "customer_id": "C001",
            "recency_days": 75,
            "frequency_365d": 2,
            "share_discount_orders_90d": 0.6,
            "email_open_rate_90d": 0.1,
            "app_sessions_30d": 0,
        },
        {
            "customer_id": "C002",
            "recency_days": 30,
            "frequency_365d": 5,
            "share_discount_orders_90d": 0.2,
            "email_open_rate_90d": 0.8,
            "app_sessions_30d": 4,
        },
        {
            "customer_id": "C003",
            "recency_days": 400,
            "frequency_365d": 0,
            "share_discount_orders_90d": 0.0,
            "email_open_rate_90d": 0.0,
            "app_sessions_30d": 0,
        },
    ]

    scores = score_customers(customers, "2026-12-03")

    assert len(scores) == 2
    assert scores[0].customer_id == "C001"
    assert scores[0].churn_probability == 0.75
    assert scores[0].model_version == "SIMULATED-DEMO"

    assert scores[1].customer_id == "C002"
    assert scores[1].churn_probability == 0.25

    assert scores[0].reason_1
    assert scores[0].reason_2
    assert scores[0].reason_3


def test_excludes_inactive_customers():
    customers = [
        {
            "customer_id": "C003",
            "recency_days": 400,
            "frequency_365d": 0,
            "share_discount_orders_90d": 0.0,
            "email_open_rate_90d": 0.0,
            "app_sessions_30d": 0,
        }
    ]

    scores = score_customers(customers, "2026-12-03")

    assert scores == []

def test_scores_customer_who_opted_out_of_marketing():
    customer = {
        "customer_id": "C004",
        "recency_days": 75,
        "frequency_365d": 2,
        "share_discount_orders_90d": 0.6,
        "email_open_rate_90d": 0.1,
        "app_sessions_30d": 0,
        "marketing_opt_out": True,
    }

    scores = score_customers([customer], "2026-12-03")

    assert len(scores) == 1
    assert scores[0].customer_id == "C004"
    assert scores[0].churn_probability == 0.75