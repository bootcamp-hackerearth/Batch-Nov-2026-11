from datetime import date
from uuid import uuid4

from flask import Blueprint, jsonify, request
from sqlalchemy import select

from churn.extensions import db
from churn.models.training_run import (
    TrainingRunModel,
    TrainingRunGuardModel
)


training_runs_bp = Blueprint(
    "training_runs",
    __name__
)


@training_runs_bp.route("/training-runs", methods=["POST"])
def create_training_run():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be valid JSON."
        }), 400

    # Validate train_end
    train_end_value = data.get("train_end")

    if not isinstance(train_end_value, str):
        return jsonify({
            "error": "train_end is required and must be a date."
        }), 400

    try:
        train_end = date.fromisoformat(train_end_value)
    except ValueError:
        return jsonify({
            "error": "train_end must use YYYY-MM-DD format."
        }), 400

    # Read month values, defaulting to 2
    valid_months = data.get("valid_months", 2)
    test_months = data.get("test_months", 2)

    # Validate month values
    if (
        isinstance(valid_months, bool)
        or not isinstance(valid_months, int)
        or valid_months <= 0
    ):
        return jsonify({
            "error": "valid_months must be a positive integer."
        }), 400

    if (
        isinstance(test_months, bool)
        or not isinstance(test_months, int)
        or test_months <= 0
    ):
        return jsonify({
            "error": "test_months must be a positive integer."
        }), 400

    try:
        # Lock the guard row so concurrent requests
        # are checked one at a time.
        guard = db.session.execute(
            select(TrainingRunGuardModel)
            .where(TrainingRunGuardModel.id == 1)
            .with_for_update()
        ).scalar_one_or_none()

        if guard is None:
            db.session.rollback()
            return jsonify({
                "error": "Training run guard is not initialized."
            }), 500

        # Check whether a run is already active
        active_run = db.session.execute(
            select(TrainingRunModel)
            .where(
                TrainingRunModel.status.in_(
                    ["queued", "running"]
                )
            )
        ).scalar_one_or_none()

        if active_run is not None:
            db.session.rollback()
            return jsonify({
                "error": "A training run is already in progress."
            }), 409

        # Generate a unique run ID
        run_id = str(uuid4())

        training_run = TrainingRunModel(
            run_id=run_id,
            train_end=train_end,
            valid_months=valid_months,
            test_months=test_months,
            status="queued"
        )

        db.session.add(training_run)
        db.session.commit()

        return jsonify({
            "run_id": run_id
        }), 202

    except Exception:
        db.session.rollback()
        raise