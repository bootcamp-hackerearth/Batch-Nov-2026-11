
from datetime import date
from uuid import uuid4
from threading import Thread

from flask import Blueprint, jsonify, request, current_app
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


def run_training_in_background(app, run_id):
    """
    Execute model training inside the Flask application context.
    """

    with app.app_context():
        from churn.services.training_service import execute_training

        try:
            execute_training(run_id)
        except Exception:
            app.logger.exception(
                "Training failed for run %s",
                run_id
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
        # Lock the guard row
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

        # Check for an existing active run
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

        # Create training run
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

        # Capture the Flask application instance
        app = current_app._get_current_object()

        # Start background training
        training_thread = Thread(
            target=run_training_in_background,
            args=(app, run_id),
            daemon=True
        )

        training_thread.start()

        return jsonify({
            "run_id": run_id
        }), 202

    except Exception:
        db.session.rollback()
        raise



@training_runs_bp.route(
    "/training-runs/<run_id>",
    methods=["GET"]
)
def get_training_run(run_id):

    training_run = db.session.get(
        TrainingRunModel,
        run_id
    )

    if training_run is None:
        return jsonify({
            "error": "Training run not found."
        }), 404

    return jsonify({
        "run_id": training_run.run_id,
        "train_end": training_run.train_end.isoformat(),
        "valid_months": training_run.valid_months,
        "test_months": training_run.test_months,
        "status": training_run.status
    }), 200
