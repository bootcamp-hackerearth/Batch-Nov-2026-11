
from datetime import datetime
from decimal import Decimal

import pytest

from churn import create_app
from churn.extensions import db
from churn.models.model_registry import ModelRegistryModel


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def add_model(
    model_version,
    trained_at,
    auc,
    precision,
    baseline_precision
):
    model = ModelRegistryModel(
        model_version=model_version,
        trained_at=trained_at,
        auc_test=Decimal(auc),
        precision_top_decile=Decimal(precision),
        baseline_precision_top_decile=Decimal(
            baseline_precision
        ),
        features=["recency_days", "frequency_365d"],
        file_path="models/model.txt"
    )

    db.session.add(model)
    db.session.commit()


def test_no_model_returns_404(client):

    response = client.get(
        "/api/v1/models/latest/metrics"
    )

    assert response.status_code == 404


def test_latest_model_metrics_are_returned(client, app):

    with app.app_context():
        add_model(
            "v1",
            datetime(2026, 11, 1),
            "0.8500",
            "0.4000",
            "0.3000"
        )

        add_model(
            "v2",
            datetime(2026, 12, 1),
            "0.9000",
            "0.4500",
            "0.3500"
        )

    response = client.get(
        "/api/v1/models/latest/metrics"
    )

    assert response.status_code == 200

    assert response.get_json() == {
        "auc_test": 0.9,
        "precision_top_decile": 0.45,
        "baseline_precision_top_decile": 0.35
    }


def test_latest_model_is_selected_by_trained_at(
    client,
    app
):

    with app.app_context():
        add_model(
            "v1",
            datetime(2026, 12, 1),
            "0.8500",
            "0.4000",
            "0.3000"
        )

        add_model(
            "v2",
            datetime(2026, 11, 1),
            "0.7000",
            "0.3500",
            "0.2500"
        )

    response = client.get(
        "/api/v1/models/latest/metrics"
    )

    assert response.status_code == 200
    assert response.get_json()["auc_test"] == 0.85


def test_missing_baseline_metric_returns_null(
    client,
    app
):

    with app.app_context():
        db.session.add(
            ModelRegistryModel(
                model_version="v1",
                trained_at=datetime(2026, 12, 1),
                auc_test=Decimal("0.8500"),
                precision_top_decile=Decimal("0.4000"),
                baseline_precision_top_decile=None,
                features=[],
                file_path="models/model.txt"
            )
        )

        db.session.commit()

    response = client.get(
        "/api/v1/models/latest/metrics"
    )

    assert response.status_code == 200
    assert response.get_json()[
        "baseline_precision_top_decile"
    ] is None
