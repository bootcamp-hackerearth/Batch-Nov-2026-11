
from churn_prediction_retention_workflow.api.app import app

from database.connection import SessionLocal
from database.score_model import ScoreModel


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

    session = SessionLocal()

    try:
        score = (
            session.query(ScoreModel)
            .order_by(ScoreModel.score_date.desc())
            .first()
        )

        assert score is not None

        customer_id = score.customer_id

    finally:
        session.close()

    response = client.get(
        f"/api/v1/customers/{customer_id}/score"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert "churn_probability" in data
    assert "reasons" in data
    assert "score_date" in data

    assert 0 <= data["churn_probability"] <= 1
    assert len(data["reasons"]) == 3


def test_customer_score_unknown_customer():
    client = app.test_client()

    response = client.get(
        "/api/v1/customers/INVALID_CUSTOMER/score"
    )

    assert response.status_code == 404
