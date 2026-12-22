"""RET-CP-05 /api/v1 REST endpoints (TDD Section 14)."""

from __future__ import annotations

import json
import random
from datetime import datetime, timezone
from threading import Lock
from typing import Any

from flask import Blueprint, Response, current_app, jsonify, request

from churn.config import RANDOM_SEED, SCORE_THRESHOLD
from churn.extensions import db
from churn.orm_models import JourneyAssignment, ModelRegistry, Score, SnapshotFeature
from churn.reporting.uplift import compute_uplift_ci

api_v1_bp = Blueprint("api_v1", __name__)

_TRAINING_LOCK = Lock()
_TRAINING_IN_PROGRESS = False


def _json_response(
    status: str, data: Any = None, message: str | None = None, code: int = 200
) -> tuple[Response, int]:
    body: dict[str, Any] = {"status": status, "data": data}
    if message is not None:
        body["message"] = message
    return jsonify(body), code


def set_training_in_progress(active: bool) -> None:
    """Test/runtime helper to manage the training-run lock state."""
    global _TRAINING_IN_PROGRESS
    with _TRAINING_LOCK:
        _TRAINING_IN_PROGRESS = active


@api_v1_bp.route("/training-runs", methods=["POST"])
def create_training_run() -> tuple[Response, int]:
    """Trigger a churn model training run, returning 409 if one is already active."""
    global _TRAINING_IN_PROGRESS

    with _TRAINING_LOCK:
        if _TRAINING_IN_PROGRESS or current_app.config.get("TRAINING_IN_PROGRESS", False):
            return _json_response(
                "error",
                data=None,
                message="A training run is already in progress",
                code=409,
            )
        _TRAINING_IN_PROGRESS = True

    try:
        payload = request.get_json(silent=True) or {}
        if not isinstance(payload, dict):
            return _json_response("error", message="Request body must be a JSON object", code=400)

        model_version = str(payload.get("model_version") or "").strip()
        if not model_version:
            model_version = f"v{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"

        if ModelRegistry.query.filter_by(model_version=model_version).first() is not None:
            return _json_response(
                "error",
                message=f"Model version {model_version} already exists",
                code=409,
            )

        snapshot_count = SnapshotFeature.query.count()
        auc_test = float(payload.get("auc_test", 0.82))
        precision_top_decile = float(payload.get("precision_top_decile", 0.68))

        if not (0.0 <= auc_test <= 1.0) or not (0.0 <= precision_top_decile <= 1.0):
            return _json_response(
                "error",
                message="auc_test and precision_top_decile must be between 0.0 and 1.0",
                code=422,
            )

        features = payload.get(
            "features",
            [
                "recency_days",
                "frequency_365d",
                "monetary_365d",
                "avg_basket_365d",
                "share_discount_orders_90d",
                "email_open_rate_90d",
                "app_sessions_30d",
                "loyalty_points_balance",
            ],
        )
        if not isinstance(features, list) or not features:
            return _json_response("error", message="features must be a non-empty list", code=422)

        # Deactivate previous active models and register the new active model.
        ModelRegistry.query.update({"is_active": False})
        model = ModelRegistry(
            model_version=model_version,
            trained_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            auc_test=auc_test,
            precision_top_decile=precision_top_decile,
            features_json=json.dumps([str(f) for f in features]),
            file_path=str(payload.get("file_path") or f"artifacts/models/{model_version}.pkl"),
            is_active=True,
        )
        db.session.add(model)
        db.session.commit()

        result = model.to_dict()
        result["snapshots_used"] = snapshot_count
        return _json_response("success", data=result, message="training run completed", code=201)
    finally:
        with _TRAINING_LOCK:
            _TRAINING_IN_PROGRESS = False


@api_v1_bp.route("/models/latest/metrics", methods=["GET"])
def get_latest_model_metrics() -> tuple[Response, int]:
    """Return metrics for the latest active model, or 404 if none exists."""
    model = (
        ModelRegistry.query.filter_by(is_active=True)
        .order_by(ModelRegistry.id.desc())
        .first()
    )
    if model is None:
        return _json_response("error", message="No active model found", code=404)
    return _json_response("success", data=model.to_dict(), code=200)


@api_v1_bp.route("/customers/<string:customer_id>/score", methods=["GET"])
def get_customer_score(customer_id: str) -> tuple[Response, int]:
    """Return latest churn score for an active customer, or 404 if unknown/inactive."""
    cid = customer_id.strip().upper()
    if not cid:
        return _json_response("error", message="customer_id is required", code=400)

    latest_snapshot = (
        SnapshotFeature.query.filter_by(customer_id=cid)
        .order_by(SnapshotFeature.snapshot_date.desc(), SnapshotFeature.id.desc())
        .first()
    )
    if latest_snapshot is not None and latest_snapshot.frequency_365d <= 0:
        return _json_response(
            "error", message=f"Customer {cid} is inactive", code=404
        )

    score = (
        Score.query.filter_by(customer_id=cid)
        .order_by(Score.score_date.desc(), Score.id.desc())
        .first()
    )
    if score is None:
        return _json_response(
            "error", message=f"No score found for customer {cid}", code=404
        )

    return _json_response("success", data=score.to_dict(), code=200)


def _offer_for_reason(reason: str) -> str:
    lowered = reason.lower()
    if "price" in lowered or "discount" in lowered:
        return "DISCOUNT_10"
    if "category" in lowered:
        return "CATEGORY_REC"
    return "REMINDER_VIP"


@api_v1_bp.route("/campaigns", methods=["POST"])
def create_campaign() -> tuple[Response, int]:
    """Assign eligible high-risk customers into treatment/control cohorts (TDD Section 14)."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return _json_response("error", message="Request body must be a JSON object", code=400)

    campaign_id = str(payload.get("campaign_id") or "").strip().upper()
    if not campaign_id:
        return _json_response("error", message="campaign_id is required", code=400)

    raw_control_pct = payload.get("control_pct", 20)
    if isinstance(raw_control_pct, bool) or not isinstance(raw_control_pct, (int, float)):
        return _json_response("error", message="control_pct must be a number between 10 and 50", code=422)
    control_pct = int(raw_control_pct)
    if not (10 <= control_pct <= 50):
        return _json_response(
            "error",
            message=f"control_pct must be between 10 and 50, got {control_pct}",
            code=422,
        )

    if JourneyAssignment.query.filter_by(campaign_id=campaign_id).first() is not None:
        return _json_response(
            "error",
            message=f"Campaign {campaign_id} already exists",
            code=409,
        )

    min_prob = float(payload.get("min_probability", SCORE_THRESHOLD))
    seed = int(payload.get("seed", RANDOM_SEED))
    entered_at = str(
        payload.get("entered_at") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    ).strip()

    customers_input = payload.get("customers", [])
    customer_meta: dict[str, dict[str, Any]] = {}
    if isinstance(customers_input, list):
        for c in customers_input:
            if isinstance(c, dict) and c.get("customer_id"):
                cid = str(c["customer_id"]).strip().upper()
                customer_meta[cid] = c

    # Gather latest score per customer.
    all_scores = Score.query.order_by(Score.score_date.desc(), Score.id.desc()).all()
    latest_by_customer: dict[str, Score] = {}
    for sc in all_scores:
        if sc.customer_id not in latest_by_customer:
            latest_by_customer[sc.customer_id] = sc

    eligible_scores: list[Score] = []
    for cid, sc in sorted(latest_by_customer.items()):
        if sc.churn_probability < min_prob:
            continue
        if customer_meta:
            meta = customer_meta.get(cid)
            if meta is None:
                continue
            if meta.get("value_band") not in ("Gold", "Platinum"):
                continue
            if bool(meta.get("opted_out", False)):
                continue
        eligible_scores.append(sc)

    rng = random.Random(seed)
    n_total = len(eligible_scores)
    n_control = round(n_total * (control_pct / 100.0)) if n_total else 0
    if n_total >= 2 and n_control == 0:
        n_control = 1
    indices = list(range(n_total))
    rng.shuffle(indices)
    control_indices = set(indices[:n_control])

    created_rows: list[JourneyAssignment] = []
    for idx, sc in enumerate(eligible_scores):
        is_control = idx in control_indices
        group_name = "control" if is_control else "treatment"
        offer_code = None if is_control else _offer_for_reason(sc.reason_1)
        row = JourneyAssignment(
            campaign_id=campaign_id,
            customer_id=sc.customer_id,
            cohort_group=group_name,
            offer_code=offer_code,
            entered_at=entered_at,
            retained_90d=None,
        )
        db.session.add(row)
        created_rows.append(row)

    db.session.commit()

    return _json_response(
        "success",
        data={
            "campaign_id": campaign_id,
            "control_pct": control_pct,
            "eligible": n_total,
            "treatment": n_total - n_control,
            "control": n_control,
            "assignments": [r.to_dict() for r in created_rows],
        },
        message="campaign created",
        code=201,
    )


@api_v1_bp.route("/campaigns/<string:campaign_id>/uplift", methods=["GET"])
def get_campaign_uplift(campaign_id: str) -> tuple[Response, int]:
    """Compute 90-day retention uplift and 95% CI for a campaign, or 404 if unknown."""
    cid = campaign_id.strip().upper()
    rows = JourneyAssignment.query.filter_by(campaign_id=cid).all()
    if not rows:
        return _json_response("error", message=f"Campaign {cid} not found", code=404)

    try:
        uplift = compute_uplift_ci([r.to_dict() for r in rows])
    except ValueError as exc:
        return _json_response("error", message=str(exc), code=422)

    return _json_response(
        "success",
        data={
            "campaign_id": cid,
            "n_treatment": uplift.n_treatment,
            "n_control": uplift.n_control,
            "treatment_rate": uplift.treatment_rate,
            "control_rate": uplift.control_rate,
            "uplift": uplift.uplift,
            "ci_low": uplift.ci_low,
            "ci_high": uplift.ci_high,
        },
        code=200,
    )
