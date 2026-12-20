from datetime import date, datetime
import numpy as np
from sqlalchemy import insert
from sqlalchemy import select
from app.models import (
    SnapshotFeature,
    latest_promoted_model_statement,
    model_registry,
    score
)
import app.routes.customers as customers_module
import app.routes.training_runs as training_runs_module

def test_existing_route_paths_and_methods(client):
    routes = {
        (rule.rule, method)
        for rule in client.application.url_map.iter_rules()
        for method in rule.methods
        if method not in {"HEAD", "OPTIONS"}
    }

    assert routes == {
        ("/", "GET"),
        ("/api/v1/training-runs", "POST"),
        ("/api/v1/scores/generate", "POST"),
        ("/api/v1/models/latest/metrics", "GET"),
        ("/api/v1/customers/<customer_id>/score", "GET"),
        ("/api/v1/campaigns", "POST"),
        ("/api/v1/campaigns/<campaign_id>/uplift", "GET")
    }

def test_home_and_not_found_responses(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json == {
        "message": "Churn Prediction API is running"
    }

    response = client.get("/api/v1/models/latest/metrics")
    assert response.status_code == 404
    assert response.json == {"detail": "No model found"}

    response = client.get("/api/v1/customers/unknown/score")
    assert response.status_code == 404
    assert response.json == {
        "detail": "Unknown or inactive customer"
    }

    response = client.get("/api/v1/campaigns/unknown/uplift")
    assert response.status_code == 404
    assert response.json == {"detail": "Campaign not found"}

def test_customer_score_response_fields(client):
    engine = client.application.extensions["database_engine"]
    with engine.begin() as connection:
        connection.execute(
            insert(SnapshotFeature).values(
                customer_id="C100",
                snapshot_date=date(2026, 10, 1)
            )
        )
        connection.execute(
            insert(score).values(
                customer_id="C100",
                score_date=date(2026, 10, 1),
                churn_probability=0.75,
                reason_1="recency",
                reason_2="frequency",
                reason_3="monetary"
            )
        )

    response = client.get("/api/v1/customers/C100/score")

    assert response.status_code == 200
    assert response.json == {
        "churn_probability": 0.75,
        "reasons": ["recency", "frequency", "monetary"],
        "score_date": "2026-10-01"
    }

def test_model_metrics_response_fields(client):
    engine = client.application.extensions["database_engine"]
    with engine.begin() as connection:
        connection.execute(
            insert(model_registry).values(
                model_version="test-model",
                trained_at=datetime(2026, 10, 1, 12, 0, 0),
                auc_test=0.81,
                accuracy_test=0.76,
                precision_top_decile=0.52,
                baseline_precision_top_decile=0.44,
                is_promoted=True
            )
        )

    response = client.get("/api/v1/models/latest/metrics")

    assert response.status_code == 200
    assert response.json == {
        "auc_test": 0.81,
        "accuracy_test": 0.76,
        "precision_top_decile": 0.52,
        "baseline_precision_top_decile": 0.44
    }


def test_latest_metrics_and_scoring_use_latest_promoted_model(
    client, monkeypatch
):
    engine = client.application.extensions["database_engine"]
    with engine.begin() as connection:
        connection.execute(
            insert(model_registry),
            [
                {
                    "model_version": "promoted-model",
                    "trained_at": datetime(2026, 10, 1, 12),
                    "auc_test": 0.81,
                    "accuracy_test": 0.76,
                    "precision_top_decile": 0.55,
                    "baseline_precision_top_decile": 0.40,
                    "is_promoted": True,
                    "features": [],
                    "file_path": "promoted.joblib"
                },
                {
                    "model_version": "newer-failed-model",
                    "trained_at": datetime(2026, 10, 2, 12),
                    "auc_test": 0.99,
                    "accuracy_test": 0.99,
                    "precision_top_decile": 0.40,
                    "baseline_precision_top_decile": 0.40,
                    "is_promoted": False,
                    "features": [],
                    "file_path": "failed.joblib"
                }
            ]
        )
        connection.execute(
            insert(SnapshotFeature).values(
                customer_id="C_ACTIVE",
                snapshot_date=date(2026, 10, 1),
                recency_days=30,
                frequency_365d=5,
                share_discount_orders_90d=0.2
            )
        )

    metrics_response = client.get("/api/v1/models/latest/metrics")
    assert metrics_response.status_code == 200
    assert metrics_response.json["precision_top_decile"] == 0.55
    assert metrics_response.json["baseline_precision_top_decile"] == 0.40

    loaded_paths = []

    class StubModel:
        def predict_proba(self, features):
            return np.array([[0.25, 0.75]])

    monkeypatch.setattr(
        customers_module.joblib,
        "load",
        lambda path: loaded_paths.append(path) or StubModel()
    )
    customers_module.generate_customer_scores()

    assert loaded_paths == ["promoted.joblib"]
    with engine.connect() as connection:
        score_row = connection.execute(select(score)).mappings().one()
    assert score_row["model_version"] == "promoted-model"


def test_no_promoted_model_returns_no_active_model(client):
    engine = client.application.extensions["database_engine"]
    with engine.begin() as connection:
        connection.execute(
            insert(model_registry).values(
                model_version="failed-only-model",
                trained_at=datetime(2026, 10, 2, 12),
                auc_test=0.5,
                accuracy_test=0.5,
                precision_top_decile=0.40,
                baseline_precision_top_decile=0.40,
                features=[],
                file_path="failed.joblib"
            )
        )

    with engine.connect() as connection:
        legacy_row = connection.execute(
            select(model_registry)
        ).mappings().one()
    assert legacy_row["is_promoted"] is False

    response = client.get("/api/v1/models/latest/metrics")
    assert response.status_code == 404
    assert response.json == {"detail": "No model found"}

    score_response = client.post("/api/v1/scores/generate")
    assert score_response.status_code == 409
    assert score_response.json == {"detail": "No promoted model available"}

    with client.application.app_context():
        try:
            customers_module.generate_customer_scores()
        except LookupError as error:
            assert str(error) == "No promoted model available"
        else:
            raise AssertionError("Expected no-active-model error")


def test_precision_rounding_boundary_remains_promoted_after_persistence(
    client, monkeypatch
):
    engine = client.application.extensions["database_engine"]
    promoted_result = {
        "model_version": "rounding-boundary-model",
        "auc_test": 0.81,
        "accuracy_test": 0.76,
        "precision_top_decile": 10 / 4000,
        "baseline_precision_top_decile": 9 / 4000,
        "features": [],
        "file_path": "rounding-boundary.joblib",
        "promoted": True
    }
    monkeypatch.setattr(
        training_runs_module, "train_model", lambda **kwargs: promoted_result
    )

    training_runs_module.run_training(
        client.application, "passing-run", date(2026, 10, 1), 2, 2
    )

    with engine.connect() as connection:
        stored = connection.execute(
            select(model_registry)
        ).mappings().one()
        active = connection.execute(
            latest_promoted_model_statement()
        ).mappings().one()
    assert float(stored["precision_top_decile"]) == 0.0025
    persisted_baseline = float(stored["baseline_precision_top_decile"])
    # Numeric(5, 4) can persist this halfway value as 0.0022 or 0.0023,
    # depending on the database's decimal rounding behavior. At 0.0023 the
    # persisted metrics would fail 1.10, but the full-precision decision did
    # pass and the explicit promotion status must remain authoritative.
    assert persisted_baseline in {0.0022, 0.0023}
    assert stored["is_promoted"] is True
    assert active["model_version"] == "rounding-boundary-model"
    if persisted_baseline == 0.0023:
        assert float(stored["precision_top_decile"]) < 1.10 * persisted_baseline


def test_failed_training_does_not_replace_existing_active_model(
    client, monkeypatch
):
    engine = client.application.extensions["database_engine"]
    with engine.begin() as connection:
        connection.execute(
            insert(model_registry).values(
                model_version="existing-active-model",
                trained_at=datetime(2026, 10, 1, 12),
                auc_test=0.81,
                accuracy_test=0.76,
                precision_top_decile=0.55,
                baseline_precision_top_decile=0.40,
                is_promoted=True,
                features=[],
                file_path="active.joblib"
            )
        )

    failed_result = {
        "model_version": "failing-model",
        "auc_test": 0.99,
        "accuracy_test": 0.99,
        "precision_top_decile": 0.40,
        "baseline_precision_top_decile": 0.40,
        "features": [],
        "file_path": "failing.joblib",
        "promoted": False
    }
    monkeypatch.setattr(
        training_runs_module, "train_model", lambda **kwargs: failed_result
    )

    training_runs_module.run_training(
        client.application, "failing-run", date(2026, 10, 2), 2, 2
    )

    with engine.connect() as connection:
        registered = connection.execute(
            select(model_registry.c.model_version)
        ).scalars().all()
        active = connection.execute(
            latest_promoted_model_statement()
        ).mappings().one()
    assert registered == ["existing-active-model"]
    assert active["model_version"] == "existing-active-model"


def test_training_run_status_and_validation(client, monkeypatch):
    class NoOpThread:
        def __init__(self, target, args):
            self.target = target
            self.args = args

        def start(self):
            pass

    monkeypatch.setattr(training_runs_module, "Thread", NoOpThread)
    training_runs_module.training_in_progress = False

    try:
        response = client.post(
            "/api/v1/training-runs",
            json={"train_end": "2026-10-01"}
        )

        assert response.status_code == 202
        assert "run_id" in response.json

        response = client.post(
            "/api/v1/training-runs",
            json={"train_end": "2026-10-01"}
        )
        assert response.status_code == 409
        assert response.json == {
            "detail": "A training run is already in progress"
        }

        response = client.post(
            "/api/v1/training-runs",
            json={"train_end": "not-a-date"}
        )
        assert response.status_code == 422
        assert response.json["detail"][0]["loc"] == ["body", "train_end"]
    finally:
        training_runs_module.training_in_progress = False
