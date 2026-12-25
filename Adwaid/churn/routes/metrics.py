from flask import Blueprint
from Adwaid.churn.extensions import db
from Adwaid.churn.models.model_registry import ModelRegistry
from Adwaid.churn.services.score_service import get_customer_score

metrics_bp = Blueprint("metrics", __name__)


@metrics_bp.route("/api/v1/models/latest/metrics", methods=["GET"])
def latest_metrics():
    model = (
        db.session.execute(
            db.select(ModelRegistry).order_by(
                ModelRegistry.trained_at.desc(),
                ModelRegistry.model_version.desc(),
            )
        )
        .scalars()
        .first()
    )

    if model is None:
        return {"error": "No model found"}, 404

    baseline_precision = {"lightgbm_v1": 0.5896}.get(model.model_version)

    return {
        "model_version": model.model_version,
        "auc_test": float(model.auc_test),
        "precision_top_decile": float(model.precision_top_decile),
        "baseline_precision_top_decile": baseline_precision,
    }, 200


@metrics_bp.route("/api/v1/customers/<customer_id>/score", methods=["GET"])
def customer_score(customer_id):
    result = get_customer_score(customer_id)
    if result is None:
        return {"error": "Unknown customer"}, 404
    return result, 200
