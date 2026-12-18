
from flask import Blueprint, jsonify
from sqlalchemy import desc, select

from churn.extensions import db
from churn.models.model_registry import ModelRegistryModel


model_metrics_bp = Blueprint(
    "model_metrics",
    __name__
)


@model_metrics_bp.route(
    "/models/latest/metrics",
    methods=["GET"]
)
def get_latest_model_metrics():

    latest_model = db.session.execute(
        select(ModelRegistryModel)
        .order_by(desc(ModelRegistryModel.trained_at))
        .limit(1)
    ).scalar_one_or_none()

    if latest_model is None:
        return jsonify({
            "error": "No model found."
        }), 404

    return jsonify({
        "auc_test": (
            float(latest_model.auc_test)
            if latest_model.auc_test is not None
            else None
        ),
        "precision_top_decile": (
            float(latest_model.precision_top_decile)
            if latest_model.precision_top_decile is not None
            else None
        ),
        "baseline_precision_top_decile": (
            float(latest_model.baseline_precision_top_decile)
            if latest_model.baseline_precision_top_decile is not None
            else None
        )
    }), 200
