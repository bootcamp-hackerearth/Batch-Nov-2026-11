
from pathlib import Path

import pandas as pd

from churn_prediction_retention_workflow.api.app import app


PROJECT_DIR = Path(__file__).resolve().parents[1]

SCORES_PATH = (
    PROJECT_DIR
    / "scoring"
    / "weekly_customer_scores.csv"
)


def test_latest_model_metrics():
    client = app.test_client()

    response = client.get(
        "/api/v1/models/latest/metrics"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert "auc_test" in data
    assert "precision_top_decile" in data
    assert "baseline_precision_top_decile" in data


def test_customer_score_valid_customer():
    client = app.test_client()

    scores = pd.read_csv(
        SCORES_PATH,
        dtype={"customer_id": str},
    )

    assert not scores.empty

    # Select a customer that actually has a current score.
    customer_id = scores.iloc[0]["customer_id"]

    response = client.get(
        f"/api/v1/customers/{customer_id}/score"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert "churn_probability" in data
    assert "reasons" in data
    assert "score_date" in data

    assert len(data["reasons"]) == 3


def test_customer_score_unknown_customer():
    client = app.test_client()

    response = client.get(
        "/api/v1/customers/INVALID_CUSTOMER/score"
    )

    assert response.status_code == 404
