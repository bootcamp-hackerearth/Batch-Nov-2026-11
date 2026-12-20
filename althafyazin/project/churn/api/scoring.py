
from flask import Blueprint, jsonify

from churn.extensions import db
from churn.services.scoring_service import execute_scoring


scoring_bp = Blueprint(
    "scoring",
    __name__
)


@scoring_bp.route(
    "/scoring-runs",
    methods=["POST"]
)
def create_scoring_run():

    try:
        result = execute_scoring()

        return jsonify({
            "message": "Customer scoring completed successfully.",
            **result
        }), 200

    except Exception as error:

        db.session.rollback()

        return jsonify({
            "error": str(error)
        }), 500
