from flask import Blueprint

uplift_bp = Blueprint("uplift",__name__)

@uplift_bp.route("/api/v1/campaigns/<campaign_id>/uplift",methods=["GET"])
def campaign_uplift(campaign_id):

    if campaign_id != "CMP001":

        return {
            "error": "Unknown campaign"
        }, 404

    return {
        "treatment_rate": 0.18,
        "control_rate": 0.15,
        "uplift": 0.03,
        "ci_low": -0.003,
        "ci_high": 0.063,
        "offer_cost": 5000,
        "value_saved": 100000,
        "guardrail_ok": True
    }, 200