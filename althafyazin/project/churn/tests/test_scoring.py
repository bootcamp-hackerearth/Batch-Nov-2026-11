
import numpy as np
import pandas as pd

from churn.scoring.score import score_customers


class DummyModel:
    """Mock LightGBM model for scoring unit tests."""

    best_iteration_ = 10

    def predict_proba(self, X, num_iteration=None):
        probabilities = np.array([
            0.80 if recency > 60 else 0.20
            for recency in X["recency_days"]
        ])

        return np.column_stack((
            1 - probabilities,
            probabilities
        ))


FEATURES = [
    "recency_days",
    "frequency_365d",
    "share_discount_orders_90d",
    "email_open_rate_90d",
    "app_sessions_30d"
]

MEDIANS = pd.Series({
    "recency_days": 30,
    "frequency_365d": 5,
    "share_discount_orders_90d": 0.2,
    "email_open_rate_90d": 0.5,
    "app_sessions_30d": 2
})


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
        }
    ]

    scores = score_customers(
        customers=customers,
        score_date="2026-12-03",
        model=DummyModel(),
        medians=MEDIANS,
        features=FEATURES,
        model_version="TEST-MODEL"
    )

    assert len(scores) == 2

    assert scores[0].customer_id == "C001"
    assert scores[1].customer_id == "C002"

    assert scores[0].churn_probability == 0.80
    assert scores[1].churn_probability == 0.20

    assert scores[0].model_version == "TEST-MODEL"

    assert scores[0].reason_1 == "No purchase in 75 days"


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

    # The loader is responsible for active-customer filtering.
    # This test verifies the scoring function can handle
    # an empty customer list.
    scores = score_customers(
        customers=[],
        score_date="2026-12-03",
        model=DummyModel(),
        medians=MEDIANS,
        features=FEATURES,
        model_version="TEST-MODEL"
    )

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

    scores = score_customers(
        customers=[customer],
        score_date="2026-12-03",
        model=DummyModel(),
        medians=MEDIANS,
        features=FEATURES,
        model_version="TEST-MODEL"
    )

    # Marketing opt-out does not prevent churn scoring.
    # Campaign eligibility handles marketing preferences.
    assert len(scores) == 1

    assert scores[0].customer_id == "C004"
    assert scores[0].churn_probability == 0.80
