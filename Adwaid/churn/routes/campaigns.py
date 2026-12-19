import uuid
from flask import Blueprint, request
from Adwaid.churn.config import RANDOM_SEED, SCORE_THRESHOLD
from Adwaid.churn.extensions import db
from Adwaid.churn.journeys.assign import assign_groups
from Adwaid.churn.models.journey_assignment import JourneyAssignment
from Adwaid.churn.models.score import Score

campaigns_bp = Blueprint("campaigns", __name__)


@campaigns_bp.route("/api/v1/campaigns", methods=["POST"])
def create_campaign():
    data = request.get_json(silent=True) or {}
    control_pct = data.get("control_pct")

    if control_pct is None or not (10 <= float(control_pct) <= 50):
        return {"error": "control_pct must be between 10 and 50"}, 422

    campaign_id = data.get("campaign_id") or f"CMP-{uuid.uuid4().hex[:8].upper()}"
    threshold = float(data.get("score_threshold", SCORE_THRESHOLD))
    seed = int(data.get("seed", RANDOM_SEED))

    latest_date = db.session.query(db.func.max(Score.score_date)).scalar()
    eligible_ids = []
    if latest_date is not None:
        rows = (
            db.session.query(Score.customer_id)
            .filter(
                Score.score_date == latest_date,
                Score.churn_probability >= threshold,
            )
            .order_by(Score.customer_id.asc())
            .all()
        )
        eligible_ids = [r[0] for r in rows]

    eligible = len(eligible_ids)
    assignments = assign_groups(eligible_ids, control_pct=int(control_pct), seed=seed) if eligible else {}

    for cust_id, grp in assignments.items():
        offer_code = None if grp == "control" else data.get("offer_code", "RET10")
        db.session.add(
            JourneyAssignment(
                campaign_id=campaign_id,
                customer_id=cust_id,
                group_name=grp,
                offer_code=offer_code,
            )
        )

    db.session.commit()

    control_count = sum(1 for g in assignments.values() if g == "control")
    treatment_count = eligible - control_count

    return {
        "campaign_id": campaign_id,
        "eligible": eligible,
        "treatment": treatment_count,
        "control": control_count,
    }, 201