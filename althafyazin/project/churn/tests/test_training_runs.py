
import uuid
from datetime import date

import pytest

from churn import create_app
from churn.extensions import db
from churn.models.training_run import (
    TrainingRunModel,
    TrainingRunGuardModel
)


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    with app.app_context():
        db.create_all()

        # Initialize the guard row required by the API
        db.session.add(
            TrainingRunGuardModel(id=1)
        )
        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture(autouse=True)
def disable_background_threads(monkeypatch):
    """
    Prevent actual background training from starting during API tests.
    """

    monkeypatch.setattr(
        "churn.api.training_runs.Thread.start",
        lambda self: None
    )


def valid_payload():
    return {
        "train_end": "2026-12-01",
        "valid_months": 2,
        "test_months": 2
    }


def test_create_training_run_returns_202(client, app):
    response = client.post(
        "/api/v1/training-runs",
        json=valid_payload()
    )

    assert response.status_code == 202

    data = response.get_json()

    assert "run_id" in data

    # Verify that the run ID is a valid UUID
    uuid.UUID(data["run_id"])

    # Verify that the run was saved in the database
    with app.app_context():
        run = db.session.get(
            TrainingRunModel,
            data["run_id"]
        )

        assert run is not None
        assert run.status == "queued"


def test_second_training_run_returns_409(client):
    # First request creates a queued run
    first_response = client.post(
        "/api/v1/training-runs",
        json=valid_payload()
    )

    assert first_response.status_code == 202

    # Second request should be rejected
    second_response = client.post(
        "/api/v1/training-runs",
        json=valid_payload()
    )

    assert second_response.status_code == 409

    assert second_response.get_json()["error"] == (
        "A training run is already in progress."
    )


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"valid_months": 2, "test_months": 2},
        {"train_end": "invalid-date"},
        {"train_end": "2026-12-01", "valid_months": 0},
        {"train_end": "2026-12-01", "test_months": -1},
        {"train_end": "2026-12-01", "valid_months": "2"},
        {"train_end": "2026-12-01", "test_months": True},
    ]
)
def test_invalid_payload_returns_400(client, payload):
    response = client.post(
        "/api/v1/training-runs",
        json=payload
    )

    assert response.status_code == 400


def test_invalid_json_returns_400(client):
    response = client.post(
        "/api/v1/training-runs",
        data="this is not JSON",
        content_type="application/json"
    )

    assert response.status_code == 400


def test_default_month_values_are_two(client, app):
    payload = {
        "train_end": "2026-12-01"
    }

    response = client.post(
        "/api/v1/training-runs",
        json=payload
    )

    assert response.status_code == 202

    run_id = response.get_json()["run_id"]

    with app.app_context():
        run = db.session.get(
            TrainingRunModel,
            run_id
        )

        assert run.valid_months == 2
        assert run.test_months == 2


def test_running_training_run_returns_409(client, app):
    with app.app_context():
        running_run = TrainingRunModel(
            run_id=str(uuid.uuid4()),
            train_end=date(2026, 12, 1),
            valid_months=2,
            test_months=2,
            status="running"
        )

        db.session.add(running_run)
        db.session.commit()

    response = client.post(
        "/api/v1/training-runs",
        json=valid_payload()
    )

    assert response.status_code == 409
