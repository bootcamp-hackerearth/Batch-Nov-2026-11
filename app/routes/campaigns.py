from datetime import date
import random

from flask import Blueprint, jsonify
from sqlalchemy import desc, func, insert, select

from ..database import get_engine
from ..models import (
    SnapshotFeature,
    campaign,
    journey_assignment,
    score
)
from . import read_integer, read_json_body, read_number, validation_error


campaigns = Blueprint("campaigns", __name__)


def check_offer_cost_guardrail(offer_cost, expected_value_saved):
    return offer_cost <= 0.08 * expected_value_saved


@campaigns.post("/api/v1/campaigns")
def create_campaign():
    body, error_response = read_json_body()
    if error_response:
        return error_response

    campaign_id = body.get("campaign_id")
    if not isinstance(campaign_id, str):
        return validation_error(
            "campaign_id",
            "Input should be a valid string",
            "string_type" if campaign_id is not None else "missing"
        )

    min_probability, error_response = read_number(
        body.get("min_probability"), "min_probability", default=0.60
    )
    if error_response:
        return error_response

    bands = body.get("bands", ["Gold", "Platinum"])
    if not isinstance(bands, list) or not all(
        isinstance(band, str) for band in bands
    ):
        return validation_error(
            "bands", "Input should be a valid list of strings", "list_type"
        )

    control_pct, error_response = read_integer(
        body.get("control_pct"), "control_pct", required=True
    )
    if error_response:
        return error_response
    if control_pct < 10 or control_pct > 50:
        return validation_error(
            "control_pct",
            "Input should be greater than or equal to 10 and less than or equal to 50",
            "greater_than_equal"
        )

    seed, error_response = read_integer(
        body.get("seed"), "seed", required=True
    )
    if error_response:
        return error_response

    # Get the latest snapshot for each customer
    latest_snapshots = (
        select(
            SnapshotFeature.customer_id.label("customer_id"),
            SnapshotFeature.monetary_365d.label("monetary_365d"),
            func.row_number().over(
                partition_by=SnapshotFeature.customer_id,
                order_by=desc(SnapshotFeature.snapshot_date)
            ).label("rn")
        ).subquery()
    )

    # Get the latest churn score for each customer
    latest_scores = (
        select(
            score.c.customer_id,
            score.c.churn_probability,
            score.c.reason_1,
            func.row_number().over(
                partition_by=score.c.customer_id,
                order_by=desc(score.c.score_date)
            ).label("rn")
        ).subquery()
    )

    # Find customers who meet the campaign eligibility rules
    eligible_query = (
        select(
            latest_snapshots.c.customer_id,
            latest_snapshots.c.monetary_365d,
            latest_scores.c.churn_probability,
            latest_scores.c.reason_1
        )
        .select_from(
            latest_snapshots.join(
                latest_scores,
                latest_snapshots.c.customer_id
                == latest_scores.c.customer_id
            )
        )
        .where(
            latest_snapshots.c.rn == 1,
            latest_scores.c.rn == 1,
            latest_scores.c.churn_probability >= min_probability
        )
    )

    with get_engine().begin() as connection:
        # Prevent duplicate campaign IDs
        existing_campaign = connection.execute(
            select(campaign.c.campaign_id)
            .where(campaign.c.campaign_id == campaign_id)
        ).first()

        if existing_campaign:
            return jsonify({"detail": "Campaign ID already exists"}), 409

        customer_rows = connection.execute(
            eligible_query
        ).mappings().all()

        # Classify customer value using latest monetary value
        eligible_customers = []

        for customer in customer_rows:
            spend = float(customer["monetary_365d"] or 0)

            if spend <= 70965.86:
                value_band = "Silver"
            elif spend <= 86788.12:
                value_band = "Gold"
            else:
                value_band = "Platinum"

            if value_band in bands:
                eligible_customers.append(customer)

        # Reproducible control-group assignment
        customer_ids = [
            customer["customer_id"]
            for customer in eligible_customers
        ]

        rng = random.Random(seed)
        rng.shuffle(customer_ids)

        control_count = round(
            len(customer_ids) * control_pct / 100
        )

        control_ids = set(customer_ids[:control_count])

        # Save campaign configuration
        connection.execute(
            insert(campaign).values(
                campaign_id=campaign_id,
                min_probability=min_probability,
                bands=bands,
                control_pct=control_pct,
                seed=seed
            )
        )

        # Save customer journey assignments
        assignments = []

        for customer in eligible_customers:
            customer_id = customer["customer_id"]

            if customer_id in control_ids:
                group = "control"
                offer_code = None
            else:
                group = "treatment"

                reason = str(customer["reason_1"] or "").lower()

                if "price" in reason or "discount" in reason:
                    offer_code = "DISCOUNT_OFFER"
                elif "categor" in reason:
                    offer_code = "CATEGORY_RECOMMENDATION"
                elif "recency" in reason:
                    offer_code = "REMINDER"
                else:
                    offer_code = "RETENTION_OFFER"

            assignments.append({
                "campaign_id": campaign_id,
                "customer_id": customer_id,
                "group": group,
                "offer_code": offer_code,
                "entered_at": date.today()
            })

        if assignments:
            connection.execute(
                insert(journey_assignment),
                assignments
            )

    return jsonify({
        "eligible": len(eligible_customers),
        "treatment": len(eligible_customers) - control_count,
        "control": control_count
    }), 201


@campaigns.get("/api/v1/campaigns/<campaign_id>/uplift")
def get_campaign_uplift(campaign_id):
    with get_engine().connect() as connection:
        # Check whether the campaign exists
        campaign_result = connection.execute(
            select(campaign.c.campaign_id)
            .where(campaign.c.campaign_id == campaign_id)
        ).first()

        if campaign_result is None:
            return jsonify({"detail": "Campaign not found"}), 404

        # Get treatment and control retention counts
        results = connection.execute(
            select(
                journey_assignment.c.group,
                func.count().label("total_customers"),
                func.count(
                    journey_assignment.c.retained_90d
                ).label("completed"),
                func.sum(
                    journey_assignment.c.retained_90d
                ).label("retained_customers")
            )
            .where(
                journey_assignment.c.campaign_id == campaign_id
            )
            .group_by(journey_assignment.c.group)
        ).mappings().all()

    groups = {
        "treatment": {
            "total": 0,
            "completed": 0,
            "retained": 0
        },
        "control": {
            "total": 0,
            "completed": 0,
            "retained": 0
        }
    }

    for row in results:
        group_name = row["group"].lower()

        if group_name in groups:
            groups[group_name] = {
                "total": row["total_customers"],
                "completed": row["completed"],
                "retained": row["retained_customers"] or 0
            }

    treatment = groups["treatment"]
    control = groups["control"]

    treatment_rate = (
        treatment["retained"] / treatment["completed"]
        if treatment["completed"] else 0
    )

    control_rate = (
        control["retained"] / control["completed"]
        if control["completed"] else 0
    )

    uplift = treatment_rate - control_rate

    return jsonify({
        "campaign_id": campaign_id,
        "treatment_retention_rate": round(treatment_rate, 4),
        "control_retention_rate": round(control_rate, 4),
        "uplift": round(uplift, 4)
    })
