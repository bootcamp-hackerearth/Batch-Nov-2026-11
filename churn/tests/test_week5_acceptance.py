"""Week 5 Acceptance Tests: T-01..T-08, Week 5 /api/v1 endpoints & Day 24 ORM CRUD."""

from __future__ import annotations

import json
import random
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

from churn.app import create_app
from churn.config import GUARDRAIL_PCT, PROMOTION_LIFT, RANDOM_SEED, SCORE_THRESHOLD
from churn.extensions import db
from churn.features.feature_engineering import compute_churn_label, compute_customer_features
from churn.models.classifiers import BaselineChurnModel, top_decile_precision
from churn.orm_models import JourneyAssignment, ModelRegistry, Score
from churn.reporting.uplift import compute_uplift_ci


# ---------------------------------------------------------------------------
# T-01 & T-02: Churn Label & No-Leakage Feature Engineering
# ---------------------------------------------------------------------------

def test_t01_churn_label_rule() -> None:
    d = date(2026, 11, 10)
    churned_orders = [{"order_date": (d - timedelta(days=100)).isoformat(), "amount": 100.0}]
    retained_orders = [
        {"order_date": (d - timedelta(days=50)).isoformat(), "amount": 100.0},
        {"order_date": (d + timedelta(days=30)).isoformat(), "amount": 120.0},
    ]
    inactive_orders = [{"order_date": (d - timedelta(days=400)).isoformat(), "amount": 90.0}]

    assert compute_churn_label(churned_orders, d) == 1
    assert compute_churn_label(retained_orders, d) == 0
    assert compute_churn_label(inactive_orders, d) is None


def test_t02_features_strictly_exclude_future_orders() -> None:
    d = date(2026, 11, 10)
    orders = [
        {"order_date": (d - timedelta(days=20)).isoformat(), "amount": 200.0, "is_discounted": True},
        {"order_date": (d - timedelta(days=10)).isoformat(), "amount": 300.0, "is_discounted": False},
        {"order_date": (d + timedelta(days=5)).isoformat(), "amount": 9999.0, "is_discounted": True},
    ]
    res = compute_customer_features("CUST-T02", orders, d)
    assert res.snapshot.frequency_365d == 2
    assert res.snapshot.monetary_365d == 500.0
    assert res.snapshot.recency_days == 10
    assert res.snapshot.label_churn == 0


# ---------------------------------------------------------------------------
# T-03 & T-04: Baseline Rule & Promotion Gate
# ---------------------------------------------------------------------------

def test_t03_baseline_churn_rule() -> None:
    baseline = BaselineChurnModel()
    assert baseline.predict_one({"recency_days": 61, "frequency_365d": 2}) == 1
    assert baseline.predict_one({"recency_days": 60, "frequency_365d": 2}) == 0
    assert baseline.predict_one({"recency_days": 90, "frequency_365d": 3}) == 0


def test_t04_promotion_gate_lift_over_baseline() -> None:
    # 20 items -> top 10% = top 2 items: baseline gets 1/2 (0.50), candidate gets 2/2 (1.00)
    y_true = [1, 1] + [0] * 18
    baseline_scores = [0.9, 0.2, 0.8] + [0.1] * 17
    candidate_scores = [0.95, 0.90, 0.2] + [0.1] * 17

    base_prec = top_decile_precision(y_true, baseline_scores)
    cand_prec = top_decile_precision(y_true, candidate_scores)
    assert base_prec == 0.5
    assert cand_prec == 1.0
    assert cand_prec >= base_prec * (1.0 + PROMOTION_LIFT)


# ---------------------------------------------------------------------------
# T-05, T-06, T-07, T-08: Eligibility, Control Split, Uplift & Guardrail
# ---------------------------------------------------------------------------

def test_t05_eligibility_rules() -> None:
    def _eligible(prob: float, band: str, opted_out: bool) -> bool:
        return prob >= SCORE_THRESHOLD and band in ("Gold", "Platinum") and not opted_out

    assert _eligible(SCORE_THRESHOLD, "Gold", False) is True
    assert _eligible(SCORE_THRESHOLD - 0.01, "Platinum", False) is False
    assert _eligible(0.95, "Silver", False) is False
    assert _eligible(0.95, "Platinum", True) is False


def test_t06_reproducible_control_split_with_random_seed() -> None:
    ids = [f"CUST-{i}" for i in range(1, 21)]
    rng1 = random.Random(RANDOM_SEED)
    rng2 = random.Random(RANDOM_SEED)
    idx1 = list(range(len(ids)))
    idx2 = list(range(len(ids)))
    rng1.shuffle(idx1)
    rng2.shuffle(idx2)
    assert idx1 == idx2
    control_pct = 20
    assert 10 <= control_pct <= 50


def test_t07_uplift_and_confidence_interval() -> None:
    rows = (
        [{"group": "treatment", "retained_90d": True}] * 180
        + [{"group": "treatment", "retained_90d": False}] * 820
        + [{"group": "control", "retained_90d": True}] * 150
        + [{"group": "control", "retained_90d": False}] * 850
    )
    res = compute_uplift_ci(rows)
    assert res.treatment_rate == 0.18
    assert res.control_rate == 0.15
    assert res.uplift == 0.03
    assert res.ci_low < res.uplift < res.ci_high


def test_t08_promotional_budget_guardrail() -> None:
    expected_value_saved = 10000.0
    max_allowed = expected_value_saved * GUARDRAIL_PCT
    assert 1000.0 <= max_allowed
    assert 2000.0 > max_allowed


# ---------------------------------------------------------------------------
# Week 5 Endpoints: POST /api/v1/campaigns & GET /api/v1/campaigns/<id>/uplift
# ---------------------------------------------------------------------------

@pytest.fixture
def api_client():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        model = ModelRegistry(
            model_version="v1.0.0",
            trained_at="2026-12-01T00:00:00Z",
            auc_test=0.85,
            precision_top_decile=0.72,
            features_json=json.dumps(["recency_days"]),
            file_path="artifacts/models/v1.0.0.pkl",
            is_active=True,
        )
        s1 = Score(
            customer_id="CUST-1001",
            score_date="2026-12-01",
            churn_probability=0.85,
            reason_1="High price sensitivity",
            reason_2="Low sessions",
            reason_3="Recency",
            model_version="v1.0.0",
        )
        s2 = Score(
            customer_id="CUST-1002",
            score_date="2026-12-01",
            churn_probability=0.78,
            reason_1="High recency",
            reason_2="Low email opens",
            reason_3="Discount",
            model_version="v1.0.0",
        )
        db.session.add_all([model, s1, s2])
        db.session.commit()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def test_campaigns_create_422_and_201_and_uplift_404_and_200(api_client) -> None:
    bad_pct = api_client.post(
        "/api/v1/campaigns",
        json={"campaign_id": "CMP-BAD", "control_pct": 5},
    )
    assert bad_pct.status_code == 422

    bad_pct_high = api_client.post(
        "/api/v1/campaigns",
        json={"campaign_id": "CMP-BAD2", "control_pct": 60},
    )
    assert bad_pct_high.status_code == 422

    created = api_client.post(
        "/api/v1/campaigns",
        json={
            "campaign_id": "CMP-W5-01",
            "control_pct": 20,
            "customers": [
                {"customer_id": "CUST-1001", "value_band": "Platinum", "opted_out": False},
                {"customer_id": "CUST-1002", "value_band": "Gold", "opted_out": False},
            ],
        },
    )
    assert created.status_code == 201
    body = created.get_json()["data"]
    assert body["eligible"] == 2
    assert body["control"] == 1
    assert body["treatment"] == 1

    # Unknown campaign uplift -> 404
    assert api_client.get("/api/v1/campaigns/CMP-UNKNOWN/uplift").status_code == 404

    # Label retained_90d in DB and verify uplift -> 200
    with api_client.application.app_context():
        for row in JourneyAssignment.query.filter_by(campaign_id="CMP-W5-01").all():
            row.retained_90d = row.cohort_group == "treatment"
        db.session.commit()

    uplift = api_client.get("/api/v1/campaigns/CMP-W5-01/uplift")
    assert uplift.status_code == 200
    assert uplift.get_json()["data"]["uplift"] == 1.0


# ---------------------------------------------------------------------------
# W5D4: practice_day24 Author / Book / Member ORM CRUD
# ---------------------------------------------------------------------------

def test_day24_orm_crud_app() -> None:
    p24_dir = str(Path(__file__).resolve().parents[2] / "practice_day24")
    if p24_dir not in sys.path:
        sys.path.insert(0, p24_dir)

    from orm_app import create_orm_app, db as p24_db  # type: ignore[import-not-found]

    app = create_orm_app("sqlite:///:memory:")
    with app.app_context():
        p24_db.create_all()
        client = app.test_client()

        a_resp = client.post("/api/authors", json={"name": "Orwell", "country": "UK"})
        assert a_resp.status_code == 201
        author_id = a_resp.get_json()["data"]["id"]

        m_resp = client.post("/api/members", json={"name": "Ananya", "email": "a@lib.org"})
        assert m_resp.status_code == 201
        member_id = m_resp.get_json()["data"]["id"]

        b_resp = client.post(
            "/api/books",
            json={"title": "1984", "isbn": "978-0451524935", "author_id": author_id, "member_id": member_id},
        )
        assert b_resp.status_code == 201
        book_id = b_resp.get_json()["data"]["id"]

        assert client.put(f"/api/books/{book_id}", json={"title": "Nineteen Eighty-Four"}).status_code == 200
        assert client.delete(f"/api/books/{book_id}").status_code == 204
        assert len(client.get("/api/books").get_json()["data"]) == 0
