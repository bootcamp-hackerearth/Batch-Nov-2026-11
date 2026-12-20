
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
from churn.models.offer_cost import OfferCostModel
from churn.models.snapshot_feature import SnapshotFeatureModel

from churn.reporting.guardrail import check_offer_cost_guardrail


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

        # 7. Retrieve latest scores for each customer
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

    # 1. Retrieve campaign assignments
    assignments = db.session.execute(
        select(JourneyAssignmentModel).where(
            JourneyAssignmentModel.campaign_id == campaign_id
        )
    ).scalars().all()

    if not assignments:
        return jsonify({
            "error": "Campaign not found."
        }), 404

    # 2. Separate treatment and control groups
    treatment = [
        assignment for assignment in assignments
        if assignment.assignment_group == "treatment"
    ]

    control = [
        assignment for assignment in assignments
        if assignment.assignment_group == "control"
    ]

    n_t = len(treatment)
    n_c = len(control)

    if n_t == 0 or n_c == 0:
        return jsonify({
            "error": "Both treatment and control groups are required."
        }), 422

    # 3. Default financial response
    financial_result = {
        "offer_cost": None,
        "value_saved": None,
        "max_offer_cost": None,
        "guardrail_ok": None,
        "cost_type": None,
        "value_saved_type": None,
        "financial_status": "unavailable"
    }

    # 4. Retrieve estimated offer costs
    offer_rows = db.session.execute(
        select(OfferCostModel)
    ).scalars().all()

    offer_costs = {
        offer.offer_code: float(offer.estimated_cost)
        for offer in offer_rows
    }

    # 5. Check that every treatment offer has a configured cost
    missing_offer_codes = sorted({
        assignment.offer_code
        for assignment in treatment
        if (
            assignment.offer_code is None
            or assignment.offer_code not in offer_costs
        )
    })

    financial_data_complete = not missing_offer_codes
    total_offer_cost = 0.0

    if financial_data_complete:

        total_offer_cost = sum(
            offer_costs[assignment.offer_code]
            for assignment in treatment
        )

        # 6. Retrieve score and snapshot data
        treated_customers = []

        for assignment in treatment:

            score = db.session.execute(
                select(ScoreModel).where(
                    ScoreModel.customer_id == assignment.customer_id,
                    ScoreModel.score_date <= assignment.entered_at
                ).order_by(
                    desc(ScoreModel.score_date),
                    desc(ScoreModel.model_version)
                ).limit(1)
            ).scalar_one_or_none()

            snapshot = db.session.execute(
                select(SnapshotFeatureModel).where(
                    SnapshotFeatureModel.customer_id
                    == assignment.customer_id,
                    SnapshotFeatureModel.snapshot_date
                    <= assignment.entered_at
                ).order_by(
                    desc(SnapshotFeatureModel.snapshot_date)
                ).limit(1)
            ).scalar_one_or_none()

            if (
                score is None
                or snapshot is None
                or snapshot.monetary_365d is None
            ):
                financial_data_complete = False
                break

            treated_customers.append({
                "churn_probability": float(
                    score.churn_probability
                ),
                "monetary_365d": float(
                    snapshot.monetary_365d
                )
            })

        # 7. Calculate guardrail when all required data exists
        if financial_data_complete:

            guardrail = check_offer_cost_guardrail(
                offer_cost=total_offer_cost,
                treated_customers=treated_customers
            )

            financial_result = {
                "offer_cost": round(total_offer_cost, 2),
                "value_saved": round(
                    guardrail["expected_value_saved"], 2
                ),
                "max_offer_cost": round(
                    guardrail["max_offer_cost"], 2
                ),
                "guardrail_ok": guardrail["guardrail_ok"],
                "cost_type": "sample_estimate",
                "value_saved_type": "expected_value_proxy",
                "financial_status": "available"
            }

    # 8. Check pending retention outcomes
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
            **financial_result
        }), 200

    # 9. Calculate retention uplift
    retained_treatment = sum(
        assignment.retained_90d is True
        for assignment in treatment
    )

    retained_control = sum(
        assignment.retained_90d is True
        for assignment in control
    )

    result = calculate_uplift(
        retained_treatment=retained_treatment,
        n_t=n_t,
        retained_control=retained_control,
        n_c=n_c
    )

    # 10. Return completed campaign report
    return jsonify({
        "campaign_id": campaign_id,
        "status": "completed",
        "eligible": len(assignments),
        "treatment": n_t,
        "control": n_c,
        "retained_treatment": retained_treatment,
        "retained_control": retained_control,
        **result,
        **financial_result
    }), 200
