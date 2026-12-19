from flask import Blueprint
from Adwaid.churn.extensions import db
from Adwaid.churn.models.journey_assignment import JourneyAssignment
from Adwaid.churn.reporting.guardrail import check_guardrail
from Adwaid.churn.reporting.uplift import calculate_uplift

uplift_bp = Blueprint("uplifts", __name__)


@uplift_bp.route("/api/v1/campaigns/<campaign_id>/uplift", methods=["GET"])
def campaign_uplift(campaign_id):
    rows = (
        db.session.query(JourneyAssignment.group_name, JourneyAssignment.retained_90d)
        .filter(JourneyAssignment.campaign_id == campaign_id)
        .all()
    )
    if not rows:
        return {"error": "Unknown campaign"}, 404

    t_rows = [r[1] for r in rows if r[0] == "treatment" and r[1] is not None]
    c_rows = [r[1] for r in rows if r[0] == "control" and r[1] is not None]

    t_total = len(t_rows)
    c_total = len(c_rows)
    if t_total == 0 or c_total == 0:
        return {"error": "Insufficient outcome data for uplift"}, 409

    t_retained = sum(1 for v in t_rows if int(v) == 1)
    c_retained = sum(1 for v in c_rows if int(v) == 1)

    metrics = calculate_uplift(t_retained, t_total, c_retained, c_total)
    offer_cost = float(t_retained * 50)
    value_saved = float(max(0, t_retained - c_retained) * 1000)
    guardrail_ok = check_guardrail(offer_cost, value_saved)

    return {
        "campaign_id": campaign_id,
        "treatment_rate": round(metrics["treatment_rate"], 4),
        "control_rate": round(metrics["control_rate"], 4),
        "uplift": round(metrics["uplift"], 4),
        "ci_low": round(metrics["ci_low"], 4),
        "ci_high": round(metrics["ci_high"], 4),
        "offer_cost": offer_cost,
        "value_saved": value_saved,
        "guardrail_ok": guardrail_ok,
    }, 200