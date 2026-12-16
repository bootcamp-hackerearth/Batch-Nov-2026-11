from flask import Blueprint
from flask import request

campaigns_bp = Blueprint( "campaigns",__name__)

@campaigns_bp.route("/api/v1/campaigns",methods=["POST"])
def create_campaign():

    data = request.get_json()

    control_pct = data.get("control_pct")

    if control_pct < 10 or control_pct > 50:

        return {
            "error":
            "control_pct must be between 10 and 50"
        }, 422

    eligible = 100

    control = int(eligible * control_pct / 100)

    treatment = eligible - control

    return {
        "eligible": eligible,
        "treatment": treatment,
        "control": control
    }, 201