from datetime import date, datetime
from threading import Lock, Thread
from uuid import uuid4

from flask import Blueprint, current_app, jsonify
from sqlalchemy import insert

from ..database import get_engine
from ..models import model_registry
from ..training import train_model
from . import read_integer, read_json_body, validation_error

training_runs = Blueprint("training_runs", __name__)
training_in_progress = False
training_lock = Lock()

def run_training(app, run_id, train_end, valid_months, test_months):
    global training_in_progress

    try:
        with app.app_context():
            result = train_model(
                train_end=train_end,
                valid_months=valid_months,
                test_months=test_months,
                data_file=app.config["TRAINING_DATA_FILE"],
                model_directory=app.config["MODEL_DIRECTORY"]
            )
            if result["promoted"]:
                with get_engine().begin() as connection:
                    connection.execute(
                        insert(model_registry).values(
                            model_version=result["model_version"],
                            trained_at=datetime.now(),
                            auc_test=result["auc_test"],
                            accuracy_test=result["accuracy_test"],
                            precision_top_decile=result[
                                "precision_top_decile"
                            ],
                            baseline_precision_top_decile=result[
                                "baseline_precision_top_decile"
                            ],
                            is_promoted=True,
                            features=result["features"],
                            file_path=result["file_path"]
                        )
                    )
                print(f"Training run {run_id} completed and promoted.")
                print("Model registry updated successfully.")
            else:
                print(
                    f"Training run {run_id} completed but did not pass R-03; "
                    "the active model was not changed."
                )
    except Exception as error:
        print(f"Training run {run_id} failed: {error}")

    finally:
        with training_lock:
            training_in_progress = False

@training_runs.get("/")
def home():
    return jsonify({"message": "Churn Prediction API is running"})

@training_runs.post("/api/v1/training-runs")
def create_training_run():
    global training_in_progress

    body, error_response = read_json_body()
    if error_response:
        return error_response

    train_end_value = body.get("train_end")
    if not isinstance(train_end_value, str):
        return validation_error("train_end", "Field required", "missing")

    try:
        train_end = date.fromisoformat(train_end_value)
    except ValueError:
        return validation_error(
            "train_end",
            "Input should be a valid date in the format YYYY-MM-DD",
            "date_from_datetime_parsing"
        )

    valid_months, error_response = read_integer(
        body.get("valid_months"), "valid_months", default=2
    )
    if error_response:
        return error_response

    test_months, error_response = read_integer(
        body.get("test_months"), "test_months", default=2
    )
    if error_response:
        return error_response

    with training_lock:
        if training_in_progress:
            return jsonify({
                "detail": "A training run is already in progress"
            }), 409

        training_in_progress = True

    run_id = str(uuid4())
    app = current_app._get_current_object()
    worker = Thread(
        target=run_training,
        args=(app, run_id, train_end, valid_months, test_months)
    )
    worker.start()

    return jsonify({"run_id": run_id}), 202