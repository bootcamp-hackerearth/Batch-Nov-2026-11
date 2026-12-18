
from flask import Blueprint, jsonify
from sqlalchemy import desc, select

from churn.config import ACTIVE_DAYS
from churn.extensions import db
from churn.models.score import ScoreModel
from churn.models.snapshot_feature import SnapshotFeatureModel


customer_scores_bp = Blueprint("customer_scores", __name__)


@customer_scores_bp.route(
    "/customers/<string:customer_id>/score",
    methods=["GET"]
)
def get_customer_score(customer_id):

    # Find the customer's latest feature snapshot.
    latest_snapshot = db.session.execute(
        select(SnapshotFeatureModel)
        .where(
            SnapshotFeatureModel.customer_id == customer_id
        )
        .order_by(desc(SnapshotFeatureModel.snapshot_date))
        .limit(1)
    ).scalar_one_or_none()

    # Check whether the customer is active.
    if (
        latest_snapshot is None
        or latest_snapshot.recency_days is None
        or latest_snapshot.recency_days > ACTIVE_DAYS
    ):
        return jsonify({
            "error": "Customer not found or inactive."
        }), 404

    # Retrieve the customer's latest churn score.
    latest_score = db.session.execute(
        select(ScoreModel)
        .where(
            ScoreModel.customer_id == customer_id
        )
        .order_by(desc(ScoreModel.score_date))
        .limit(1)
    ).scalar_one_or_none()

    if latest_score is None:
        return jsonify({
            "error": "Customer not found or inactive."
        }), 404

    return jsonify({
        "churn_probability": float(
            latest_score.churn_probability
        ),
        "reasons": [
            latest_score.reason_1,
            latest_score.reason_2,
            latest_score.reason_3
        ],
        "score_date": latest_score.score_date.isoformat()
    }), 200
