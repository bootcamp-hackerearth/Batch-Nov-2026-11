
from datetime import date

from flask import Blueprint, jsonify, request
from sqlalchemy import desc, select

from churn.extensions import db
from churn.config import (
    SCORE_THRESHOLD,
    CONTROL_PCT,
    RANDOM_SEED
)
from churn.reporting.uplift import calculate_uplift
from churn.journeys.assignment import create_campaign_assignments

from churn.models.customer_profile import CustomerProfileModel
from churn.models.journey_assignment import JourneyAssignmentModel
from churn.models.score import ScoreModel


campaigns_bp = Blueprint("campaigns", __name__)


@campaigns_bp.route("/campaigns", methods=["POST"])
def create_campaign():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be valid JSON."
        }), 400

    # 1. Validate campaign ID
    campaign_id = data.get("campaign_id")

    if not isinstance(campaign_id, str) or not campaign_id.strip():
        return jsonify({
            "error": "campaign_id is required."
        }), 400

    campaign_id = campaign_id.strip()

    # 2. Validate minimum churn probability
    min_probability = data.get(
        "min_probability",
        SCORE_THRESHOLD
    )

    if (
        isinstance(min_probability, bool)
        or not isinstance(min_probability, (int, float))
        or not 0 <= min_probability <= 1
    ):
        return jsonify({
            "error": "min_probability must be between 0 and 1."
        }), 400

    # 3. Validate customer value bands
    bands = data.get("bands", ["Gold", "Platinum"])

    if (
        not isinstance(bands, list)
        or not bands
        or any(
            band not in ("Gold", "Platinum")
            for band in bands
        )
    ):
        return jsonify({
            "error": "bands must contain Gold and/or Platinum."
        }), 400

    # 4. Validate control percentage
    control_pct = data.get("control_pct", CONTROL_PCT)

    if (
        isinstance(control_pct, bool)
        or not isinstance(control_pct, int)
        or not 10 <= control_pct <= 50
    ):
        return jsonify({
            "error": "control_pct must be between 10 and 50."
        }), 422

    # 5. Validate random seed
    seed = data.get("seed", RANDOM_SEED)

    if isinstance(seed, bool) or not isinstance(seed, int):
        return jsonify({
            "error": "seed must be an integer."
        }), 400

    try:
        # 6. Check whether campaign already exists
        existing_campaign = db.session.execute(
            select(JourneyAssignmentModel)
            .where(
                JourneyAssignmentModel.campaign_id == campaign_id
            )
            .limit(1)
        ).scalar_one_or_none()

        if existing_campaign is not None:
            return jsonify({
                "error": "Campaign already exists."
            }), 409

        # 7. Retrieve scores, latest first for each customer
        score_rows = db.session.execute(
            select(ScoreModel).order_by(
                ScoreModel.customer_id,
                desc(ScoreModel.score_date),
                desc(ScoreModel.model_version)
            )
        ).scalars().all()

        latest_scores = {}

        for score in score_rows:
            latest_scores.setdefault(
                score.customer_id,
                {
                    "customer_id": score.customer_id,
                    "churn_probability": float(
                        score.churn_probability
                    ),
                    "top_reason_category": (
                        score.top_reason_category
                    ),
                    "reason_1": score.reason_1,
                    "reason_2": score.reason_2,
                    "reason_3": score.reason_3
                }
            )

        # 8. Retrieve eligible customer profiles
        profile_rows = db.session.execute(
            select(CustomerProfileModel).where(
                CustomerProfileModel.value_band.in_(bands),
                CustomerProfileModel.opted_out.is_(False)
            )
        ).scalars().all()

        customers = [
            {
                "customer_id": profile.customer_id,
                "value_band": profile.value_band,
                "opted_out": profile.opted_out
            }
            for profile in profile_rows
        ]

        # 9. Generate campaign assignments
        entered_at = date.today()

        result = create_campaign_assignments(
            scores=list(latest_scores.values()),
            customers=customers,
            campaign_id=campaign_id,
            control_pct=control_pct,
            seed=seed,
            entered_at=entered_at.isoformat(),
            min_probability=min_probability
        )

        # 10. Save assignments
        for assignment in result["assignments"]:

            db_assignment = JourneyAssignmentModel(
                campaign_id=campaign_id,
                customer_id=assignment["customer_id"],
                assignment_group=assignment["group"],
                offer_code=assignment["offer_code"],
                entered_at=entered_at,
                retained_90d=None
            )

            db.session.add(db_assignment)

        db.session.commit()

        # 11. Return campaign summary
        return jsonify({
            "campaign_id": campaign_id,
            "min_probability": min_probability,
            "eligible": result["eligible"],
            "treatment": result["treatment"],
            "control": result["control"]
        }), 201

    except Exception:
        db.session.rollback()
        raise



@campaigns_bp.route(
    "/campaigns/<string:campaign_id>/uplift",
    methods=["GET"]
)
def get_campaign_uplift(campaign_id):

    # 1. Retrieve all assignments for this campaign
    assignments = db.session.execute(
        select(JourneyAssignmentModel).where(
            JourneyAssignmentModel.campaign_id == campaign_id
        )
    ).scalars().all()

    # 2. Check whether campaign exists
    if not assignments:
        return jsonify({
            "error": "Campaign not found."
        }), 404

    # 3. Separate treatment and control groups
    treatment = [
        assignment
        for assignment in assignments
        if assignment.assignment_group == "treatment"
    ]

    control = [
        assignment
        for assignment in assignments
        if assignment.assignment_group == "control"
    ]

    n_t = len(treatment)
    n_c = len(control)

    # 4. Check that both groups exist
    if n_t == 0 or n_c == 0:
        return jsonify({
            "error": "Both treatment and control groups are required."
        }), 422

    # 5. Check whether all 90-day outcomes are available
    pending_count = sum(
        assignment.retained_90d is None
        for assignment in assignments
    )

    if pending_count > 0:
        return jsonify({
            "campaign_id": campaign_id,
            "status": "outcomes_pending",
            "eligible": len(assignments),
            "treatment": n_t,
            "control": n_c,
            "pending_outcomes": pending_count,
            "treatment_rate": None,
            "control_rate": None,
            "uplift": None,
            "ci_low": None,
            "ci_high": None,
            "offer_cost": None,
            "value_saved": None,
            "guardrail_ok": None
        }), 200

    # 6. Count retained customers in each group
    retained_treatment = sum(
        assignment.retained_90d is True
        for assignment in treatment
    )

    retained_control = sum(
        assignment.retained_90d is True
        for assignment in control
    )

    # 7. Calculate retention uplift and confidence interval
    result = calculate_uplift(
        retained_treatment=retained_treatment,
        n_t=n_t,
        retained_control=retained_control,
        n_c=n_c
    )

    # 8. Return uplift report
    return jsonify({
        "campaign_id": campaign_id,
        "status": "completed",
        "eligible": len(assignments),
        "treatment": n_t,
        "control": n_c,
        "retained_treatment": retained_treatment,
        "retained_control": retained_control,
        **result,
        "offer_cost": None,
        "value_saved": None,
        "guardrail_ok": None
    }), 200
