
from datetime import date
from decimal import Decimal

import pytest

from churn import create_app
from churn.extensions import db
from churn.models.score import ScoreModel
from churn.models.snapshot_feature import SnapshotFeatureModel


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    with app.app_context():

        from churn.models.training_run import (
            TrainingRunModel,
            TrainingRunGuardModel
        )
        from churn.models.model_registry import ModelRegistryModel
        from churn.models.journey_assignment import JourneyAssignmentModel

        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def add_customer_and_score(
    customer_id="C001",
    recency_days=30
):
    db.session.add(
        SnapshotFeatureModel(
            customer_id=customer_id,
            snapshot_date=date(2026, 12, 1),
            recency_days=recency_days
        )
    )

    db.session.add(
        ScoreModel(
            customer_id=customer_id,
            score_date=date(2026, 12, 2),
            model_version="v1",
            churn_probability=Decimal("0.7500"),
            reason_1="no purchase in 75 days",
            reason_2="purchase frequency dropped",
            reason_3="low app engagement"
        )
    )

    db.session.commit()


def test_get_latest_customer_score_returns_expected_response(
    client,
    app
):
    with app.app_context():
        add_customer_and_score()

    response = client.get(
        "/api/v1/customers/C001/score"
    )

    assert response.status_code == 200

    assert response.get_json() == {
        "churn_probability": 0.75,
        "reasons": [
            "no purchase in 75 days",
            "purchase frequency dropped",
            "low app engagement"
        ],
        "score_date": "2026-12-02"
    }


def test_unknown_customer_returns_404(client):

    response = client.get(
        "/api/v1/customers/UNKNOWN/score"
    )

    assert response.status_code == 404


def test_inactive_customer_returns_404(client, app):

    with app.app_context():
        add_customer_and_score(recency_days=366)

    response = client.get(
        "/api/v1/customers/C001/score"
    )

    assert response.status_code == 404


def test_customer_without_score_returns_404(client, app):

    with app.app_context():

        db.session.add(
            SnapshotFeatureModel(
                customer_id="C002",
                snapshot_date=date(2026, 12, 1),
                recency_days=10
            )
        )

        db.session.commit()

    response = client.get(
        "/api/v1/customers/C002/score"
    )

    assert response.status_code == 404


def test_latest_score_is_returned_when_multiple_scores_exist(
    client,
    app
):
    with app.app_context():

        add_customer_and_score()

        db.session.add(
            ScoreModel(
                customer_id="C001",
                score_date=date(2026, 12, 10),
                model_version="v2",
                churn_probability=Decimal("0.4200"),
                reason_1="reason A",
                reason_2="reason B",
                reason_3="reason C"
            )
        )

        db.session.commit()

    response = client.get(
        "/api/v1/customers/C001/score"
    )

    assert response.status_code == 200
    assert response.get_json()["churn_probability"] == 0.42
    assert response.get_json()["score_date"] == "2026-12-10"
