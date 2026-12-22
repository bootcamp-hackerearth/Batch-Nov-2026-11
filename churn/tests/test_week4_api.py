"""Week 4 pytest suite: SQLAlchemy ORM models, app factory, CORS, error handlers & /api/v1 endpoints."""

from __future__ import annotations

import json

import pytest
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError

from churn.app import create_app
from churn.extensions import db
from churn.orm_models import JourneyAssignment, ModelRegistry, Score, SnapshotFeature
from churn.routes.api_v1 import set_training_in_progress


@pytest.fixture
def app():
    application = create_app("testing")
    with application.app_context():
        @event.listens_for(db.engine, "connect")
        def _enable_sqlite_fk(dbapi_conn, _conn_record):
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        db.create_all()
        set_training_in_progress(False)
        yield application
        db.session.remove()
        db.drop_all()
        set_training_in_progress(False)


@pytest.fixture
def client(app):
    return app.test_client()


def test_create_app_testing_and_health(client) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_cors_header_and_json_404_error_handler(client) -> None:
    resp = client.get(
        "/api/v1/does-not-exist",
        headers={"Origin": "http://localhost:5001"},
    )
    assert resp.status_code == 404
    body = resp.get_json()
    assert body["status"] == "error"
    assert body["data"] is None
    assert resp.headers.get("Access-Control-Allow-Origin") == "http://localhost:5001"


def test_orm_models_and_constraints(app) -> None:
    with app.app_context():
        snap = SnapshotFeature(
            customer_id="CUST-1001",
            snapshot_date="2026-11-10",
            recency_days=30,
            frequency_365d=3,
            monetary_365d=1500.0,
            avg_basket_365d=500.0,
            share_discount_orders_90d=0.25,
            email_open_rate_90d=0.2,
            app_sessions_30d=2,
            loyalty_points_balance=1200,
            label_churn=0,
        )
        model = ModelRegistry(
            model_version="v1.0.0",
            trained_at="2026-12-01T10:00:00Z",
            auc_test=0.84,
            precision_top_decile=0.71,
            features_json=json.dumps(["recency_days", "frequency_365d"]),
            file_path="artifacts/models/v1.0.0.pkl",
            is_active=True,
        )
        db.session.add_all([snap, model])
        db.session.commit()

        score = Score(
            customer_id="CUST-1001",
            score_date="2026-12-01",
            churn_probability=0.78,
            reason_1="High recency",
            reason_2="Low email opens",
            reason_3="Fewer sessions",
            model_version="v1.0.0",
        )
        journey = JourneyAssignment(
            campaign_id="CMP-01",
            customer_id="CUST-1001",
            cohort_group="treatment",
            offer_code="DISCOUNT_10",
            entered_at="2026-12-02",
            retained_90d=None,
        )
        db.session.add_all([score, journey])
        db.session.commit()

        # Duplicate (customer_id, snapshot_date) violates UNIQUE constraint
        dup_snap = SnapshotFeature(
            customer_id="CUST-1001",
            snapshot_date="2026-11-10",
            recency_days=10,
            frequency_365d=1,
            monetary_365d=100.0,
            avg_basket_365d=100.0,
            share_discount_orders_90d=0.0,
            email_open_rate_90d=0.1,
            app_sessions_30d=1,
            loyalty_points_balance=100,
            label_churn=0,
        )
        db.session.add(dup_snap)
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()

        # Invalid FK on Score.model_version violates FOREIGN KEY constraint
        bad_score = Score(
            customer_id="CUST-1002",
            score_date="2026-12-01",
            churn_probability=0.5,
            reason_1="r1",
            reason_2="r2",
            reason_3="r3",
            model_version="nonexistent-version",
        )
        db.session.add(bad_score)
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()

        # Invalid group violates CHECK constraint on JourneyAssignment
        bad_journey = JourneyAssignment(
            campaign_id="CMP-01",
            customer_id="CUST-1002",
            cohort_group="invalid_group",
            offer_code=None,
            entered_at="2026-12-02",
        )
        db.session.add(bad_journey)
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()


def test_training_runs_success_and_409_conflict(client) -> None:
    resp = client.post(
        "/api/v1/training-runs",
        json={"model_version": "v2.0.0", "auc_test": 0.85, "precision_top_decile": 0.72},
    )
    assert resp.status_code == 201
    data = resp.get_json()["data"]
    assert data["model_version"] == "v2.0.0"
    assert data["is_active"] is True

    # Simulate overlapping training run -> 409 Conflict
    set_training_in_progress(True)
    try:
        conflict_resp = client.post("/api/v1/training-runs", json={"model_version": "v2.0.1"})
        assert conflict_resp.status_code == 409
        assert "already in progress" in conflict_resp.get_json()["message"].lower()
    finally:
        set_training_in_progress(False)


def test_latest_model_metrics_404_and_200(app, client) -> None:
    missing = client.get("/api/v1/models/latest/metrics")
    assert missing.status_code == 404

    with app.app_context():
        model = ModelRegistry(
            model_version="v1.1.0",
            trained_at="2026-12-10T09:00:00Z",
            auc_test=0.83,
            precision_top_decile=0.70,
            features_json=json.dumps(["recency_days"]),
            file_path="artifacts/models/v1.1.0.pkl",
            is_active=True,
        )
        db.session.add(model)
        db.session.commit()

    ok = client.get("/api/v1/models/latest/metrics")
    assert ok.status_code == 200
    assert ok.get_json()["data"]["model_version"] == "v1.1.0"


def test_customer_score_404_and_200(app, client) -> None:
    # Unknown customer -> 404
    unknown = client.get("/api/v1/customers/CUST-UNKNOWN/score")
    assert unknown.status_code == 404

    with app.app_context():
        model = ModelRegistry(
            model_version="v1.2.0",
            trained_at="2026-12-10T09:00:00Z",
            auc_test=0.86,
            precision_top_decile=0.74,
            features_json=json.dumps(["recency_days"]),
            file_path="artifacts/models/v1.2.0.pkl",
            is_active=True,
        )
        inactive_snap = SnapshotFeature(
            customer_id="CUST-INACTIVE",
            snapshot_date="2026-12-01",
            recency_days=400,
            frequency_365d=0,
            monetary_365d=0.0,
            avg_basket_365d=0.0,
            share_discount_orders_90d=0.0,
            email_open_rate_90d=0.0,
            app_sessions_30d=0,
            loyalty_points_balance=0,
            label_churn=1,
        )
        active_snap = SnapshotFeature(
            customer_id="CUST-2001",
            snapshot_date="2026-12-01",
            recency_days=45,
            frequency_365d=4,
            monetary_365d=1200.0,
            avg_basket_365d=300.0,
            share_discount_orders_90d=0.25,
            email_open_rate_90d=0.15,
            app_sessions_30d=2,
            loyalty_points_balance=900,
            label_churn=0,
        )
        score = Score(
            customer_id="CUST-2001",
            score_date="2026-12-02",
            churn_probability=0.81,
            reason_1="High recency",
            reason_2="Discount sensitivity",
            reason_3="Fewer sessions",
            model_version="v1.2.0",
        )
        db.session.add_all([model, inactive_snap, active_snap, score])
        db.session.commit()

    # Inactive customer -> 404
    inactive = client.get("/api/v1/customers/CUST-INACTIVE/score")
    assert inactive.status_code == 404

    # Active scored customer -> 200
    found = client.get("/api/v1/customers/cust-2001/score")
    assert found.status_code == 200
    payload = found.get_json()["data"]
    assert payload["customer_id"] == "CUST-2001"
    assert payload["churn_probability"] == 0.81
    assert len(payload["reasons"]) == 3
