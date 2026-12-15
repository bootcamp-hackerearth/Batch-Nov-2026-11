from flask import Blueprint

metrics_bp = Blueprint(
    "metrics",
    __name__
)

@metrics_bp.route(
    "/api/v1/models/latest/metrics",
    methods=["GET"]
)
def latest_metrics():

    model_exists = True

    if not model_exists:
        return {
            "error": "No model found"
        }, 404

    return {
        "auc_test": 0.85,
        "precision_top_decile": 0.72,
        "baseline_precision_top_decile": 0.65
    }, 200
    
    
    
@metrics_bp.route(
    "/api/v1/customers/<customer_id>/score",
    methods=["GET"]
)
def customer_score(customer_id):

    if customer_id != "C001":
        return {
            "error": "Unknown customer"
        }, 404

    return {
        "churn_probability": 0.78,
        "reasons": [
            "No purchase in 75 days",
            "Purchase frequency dropped",
            "Low app activity"
        ],
        "score_date": "2026-12-12"
    }, 200