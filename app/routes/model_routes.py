from flask import Blueprint, jsonify
from ..database import get_engine
from ..models import latest_promoted_model_statement


model_routes = Blueprint("model_routes", __name__)


@model_routes.get("/api/v1/models/latest/metrics")
def get_latest_metrics():
    with get_engine().connect() as connection:
        result = connection.execute(
            latest_promoted_model_statement()
        ).mappings().first()

    if result is None:
        return jsonify({"detail": "No model found"}), 404

    return jsonify({
        "auc_test": float(result["auc_test"]),
        "accuracy_test": (
            float(result["accuracy_test"])
            if result["accuracy_test"] is not None else None
        ),
        "precision_top_decile": float(result["precision_top_decile"]),
        "baseline_precision_top_decile": float(
            result["baseline_precision_top_decile"]
        )
    })
