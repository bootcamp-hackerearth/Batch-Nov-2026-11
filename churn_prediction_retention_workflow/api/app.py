
import os
import uuid
import threading

from datetime import date
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


import pandas as pd

from dotenv import load_dotenv
from flask import Flask, jsonify, request, render_template
from extensions import db, migrate

from database import (
    snapshot_feature_model,
    score_model,
    journey_assignment_model,
    model_registry_model,
)

from database.connection import SessionLocal
from database.model_registry_model import ModelRegistryModel
from database.journey_assignment_model import JourneyAssignmentModel
from database.snapshot_feature_model import SnapshotFeatureModel
from database.score_model import ScoreModel
from models.training_service import train_model

from journeys.journey_assignment import assign_journeys

from journeys.uplift_analysis import (
    measure_90_day_retention,
    calculate_uplift,
)

from journeys.offer_cost_guardrail import (
    prepare_treated_customers,
    evaluate_offer_cost_guardrail,
)


# Load environment variables
load_dotenv()


# Initialize Flask application
app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


# Initialize database and migrations
db.init_app(app)
migrate.init_app(app, db)


training_lock = threading.Lock()
active_run_id = None

executor = ThreadPoolExecutor(max_workers=1)


def run_training(run_id, train_end, valid_months, test_months):
    global active_run_id

    try:
        train_model(
            train_end=train_end,
            valid_months=valid_months,
            test_months=test_months,
            run_id=run_id,
        )
    except Exception:
        app.logger.exception("Training run %s failed", run_id)
    finally:
        with training_lock:
            active_run_id = None


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Customer Churn Prediction API is running",
        "status": "success"
    }), 200
    
@app.route("/dashboard", methods=["GET"])
def dashboard():
    return render_template("dashboard.html")


@app.route("/training", methods=["GET"])
def training_page():
    return render_template("training.html")


@app.route("/models", methods=["GET"])
def models_page():
    return render_template("models.html")

@app.route("/campaigns", methods=["GET"])
def campaigns_page():
    return render_template("campaigns.html")


@app.route("/api/v1/health", methods=["GET"])
def health_check():
    return jsonify({"status": "healthy"}), 200
@app.route("/api/v1/dashboard/metrics", methods=["GET"])
def dashboard_metrics():

    try:
        with SessionLocal() as session:

            # Snapshot feature counts
            snapshot_count = session.query(
                SnapshotFeatureModel
            ).count()

            # Score counts
            score_count = session.query(
                ScoreModel
            ).count()

            # Journey assignment counts
            journey_count = session.query(
                JourneyAssignmentModel
            ).count()

            treatment_count = session.query(
                JourneyAssignmentModel
            ).filter_by(group="treatment").count()

            control_count = session.query(
                JourneyAssignmentModel
            ).filter_by(group="control").count()

            retained_count = session.query(
                JourneyAssignmentModel
            ).filter(
                JourneyAssignmentModel.retained_90d.is_(True)
            ).count()

            measured_count = session.query(
                JourneyAssignmentModel
            ).filter(
                JourneyAssignmentModel.retained_90d.is_not(None)
            ).count()

            # Model registry counts
            model_count = session.query(
                ModelRegistryModel
            ).count()

            latest_model = (
                session.query(ModelRegistryModel)
                .order_by(
                    ModelRegistryModel.trained_at.desc()
                )
                .first()
            )

            latest_model_data = None

            if latest_model is not None:
                latest_model_data = {
                    "model_version": latest_model.model_version,
                    "trained_at": latest_model.trained_at.isoformat(),
                    "auc_test": float(latest_model.auc_test),
                    "precision_top_decile": float(
                        latest_model.precision_top_decile
                    )
                }

            return jsonify({
                "snapshot_feature": {
                    "count": snapshot_count
                },
                "score": {
                    "count": score_count
                },
                "journey_assignment": {
                    "total": journey_count,
                    "treatment": treatment_count,
                    "control": control_count,
                    "retained_90d": retained_count,
                    "retention_measured": measured_count
                },
                "model_registry": {
                    "total": model_count,
                    "status": (
                        "Registered"
                        if latest_model is not None
                        else "Not registered"
                    ),
                    "latest": latest_model_data
                }
            }), 200

    except Exception:
        app.logger.exception("Dashboard metrics retrieval failed")

        return jsonify({
            "error": "Could not retrieve dashboard metrics"
        }), 500

@app.route("/api/v1/training-runs", methods=["POST"])
def create_training_run():
    global active_run_id

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({
            "error": "A valid JSON request body is required"
        }), 400

    train_end = payload.get("train_end")
    valid_months = payload.get("valid_months", 2)
    test_months = payload.get("test_months", 2)

    if not isinstance(train_end, str):
        return jsonify({
            "error": "train_end must be a date in YYYY-MM-DD format"
        }), 400

    try:
        date.fromisoformat(train_end)
    except ValueError:
        return jsonify({"error": "Invalid train_end date"}), 400

    for field, value in (
        ("valid_months", valid_months),
        ("test_months", test_months),
    ):
        if type(value) is not int or value <= 0:
            return jsonify({
                "error": f"{field} must be a positive integer"
            }), 400

    with training_lock:
        if active_run_id is not None:
            return jsonify({
                "error": "A training run is already in progress",
                "run_id": active_run_id,
            }), 409

        run_id = uuid.uuid4().hex[:12]
        active_run_id = run_id

        try:
            executor.submit(
                run_training,
                run_id,
                train_end,
                valid_months,
                test_months,
            )
        except Exception:
            active_run_id = None
            app.logger.exception("Could not start training run")

            return jsonify({
                "error": "Could not start training run"
            }), 500

    return jsonify({"run_id": run_id}), 202


@app.route("/api/v1/models/latest/metrics", methods=["GET"])
def latest_model_metrics():

    with SessionLocal() as session:
        latest_model = (
            session.query(ModelRegistryModel)
            .order_by(ModelRegistryModel.trained_at.desc())
            .first()
        )

        if latest_model is None:
            return jsonify({"error": "No model found"}), 404

        features = latest_model.features or {}

        baseline_precision = features.get(
            "baseline_precision_top_decile"
        )

        if baseline_precision is None:
            return jsonify({
                "error": "Baseline precision is unavailable"
            }), 500

        return jsonify({
            "auc_test": float(latest_model.auc_test),
            "precision_top_decile": float(
                latest_model.precision_top_decile
            ),
            "baseline_precision_top_decile": float(
                baseline_precision
            )
        }), 200


@app.route("/api/v1/customers/<customer_id>/score", methods=["GET"])
def get_customer_score(customer_id):

    project_dir = Path(__file__).resolve().parents[1]

    scores_path = (
        project_dir / "scoring" / "weekly_customer_scores.csv"
    )

    if not scores_path.exists():
        return jsonify({
            "error": "Customer scores not available"
        }), 404

    scores = pd.read_csv(
        scores_path,
        dtype={"customer_id": str}
    )

    customer = scores[
        scores["customer_id"] == customer_id
    ]

    if customer.empty:
        return jsonify({
            "error": "Unknown or inactive customer"
        }), 404

    record = customer.iloc[0]

    return jsonify({
        "churn_probability": float(
            record["churn_probability"]
        ),
        "reasons": [
            record["reason_1"],
            record["reason_2"],
            record["reason_3"]
        ],
        "score_date": record["score_date"]
    }), 200


@app.route("/api/v1/campaigns", methods=["POST"])
def create_campaign():

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({
            "error": "A valid JSON request body is required"
        }), 400

    campaign_id = payload.get("campaign_id")

    entered_at = payload.get(
        "entered_at",
        date.today().isoformat()
    )

    control_pct = payload.get("control_pct", 20)
    min_probability = payload.get("min_probability", 0.60)
    bands = payload.get("bands", ["Gold", "Platinum"])
    seed = payload.get("seed", 42)

    if not isinstance(campaign_id, str) or not campaign_id.strip():
        return jsonify({
            "error": "campaign_id is required"
        }), 400

    if not isinstance(entered_at, str):
        return jsonify({
            "error": "entered_at must use YYYY-MM-DD format"
        }), 400

    try:
        entered_at = date.fromisoformat(entered_at)
    except ValueError:
        return jsonify({
            "error": "Invalid entered_at date"
        }), 400

    if type(control_pct) is not int or not 10 <= control_pct <= 50:
        return jsonify({
            "error": "control_pct must be an integer between 10 and 50"
        }), 422

    project_dir = Path(__file__).resolve().parents[1]

    scores_path = (
        project_dir / "scoring" / "weekly_customer_scores.csv"
    )

    customers_path = (
        project_dir / "data" / "customers.csv"
    )

    if not scores_path.exists() or not customers_path.exists():
        return jsonify({
            "error": "Required campaign data files are missing"
        }), 500

    scores = pd.read_csv(
        scores_path,
        dtype={"customer_id": str}
    )

    customers = pd.read_csv(
        customers_path,
        dtype={"customer_id": str}
    )

    try:
        assignments = assign_journeys(
            scores=scores,
            customers=customers,
            campaign_id=campaign_id,
            entered_at=entered_at,
            control_pct=control_pct,
            min_probability=min_probability,
            bands=bands,
            seed=seed,
        )

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 422

    records = [
        JourneyAssignmentModel(**record)
        for record in assignments.to_dict(orient="records")
    ]

    try:
        with SessionLocal() as session:

            existing_campaign = (
                session.query(JourneyAssignmentModel)
                .filter_by(campaign_id=campaign_id)
                .first()
            )

            if existing_campaign is not None:
                return jsonify({
                    "error": "Campaign ID already exists"
                }), 409

            session.add_all(records)
            session.commit()

    except Exception:
        app.logger.exception("Campaign creation failed")

        return jsonify({
            "error": "Could not create campaign"
        }), 500

    eligible = len(assignments)

    treatment = int(
        (assignments["group"] == "treatment").sum()
    )

    control = int(
        (assignments["group"] == "control").sum()
    )

    return jsonify({
        "campaign_id": campaign_id,
        "eligible": eligible,
        "treatment": treatment,
        "control": control
    }), 201


@app.route("/api/v1/campaigns/<campaign_id>/uplift", methods=["GET"])
def get_campaign_uplift(campaign_id):

    project_dir = Path(__file__).resolve().parents[1]

    transactions_path = (
        project_dir / "data" / "transactions.csv"
    )

    scores_path = (
        project_dir / "scoring" / "weekly_customer_scores.csv"
    )

    if not transactions_path.exists() or not scores_path.exists():
        return jsonify({
            "error": "Required uplift data files are missing"
        }), 500

    try:
        with SessionLocal() as session:
            assignments_db = (
                session.query(JourneyAssignmentModel)
                .filter_by(campaign_id=campaign_id)
                .all()
            )

        if not assignments_db:
            return jsonify({
                "error": "Campaign not found"
            }), 404

        assignments = pd.DataFrame([
            {
                "campaign_id": row.campaign_id,
                "customer_id": row.customer_id,
                "group": row.group,
                "entered_at": row.entered_at,
            }
            for row in assignments_db
        ])

        transactions = pd.read_csv(
            transactions_path,
            dtype={"customer_id": str}
        )

        scores = pd.read_csv(
            scores_path,
            dtype={"customer_id": str}
        )

        measured_assignments = measure_90_day_retention(
            assignments=assignments,
            transactions=transactions,
        )

        uplift_report = calculate_uplift(measured_assignments)

        treated_customers = prepare_treated_customers(
            assignments=assignments,
            scores=scores,
            transactions=transactions,
        )

        expected_value_saved = float(
            (
                treated_customers["churn_probability"]
                * treated_customers["customer_12_month_spend"]
            ).sum()
        )

        return jsonify({
            "campaign_id": campaign_id,
            "treatment_rate": uplift_report["treatment_retention_rate"],
            "control_rate": uplift_report["control_retention_rate"],
            "uplift": uplift_report["uplift"],
            "ci_low": uplift_report["ci_low"],
            "ci_high": uplift_report["ci_high"],
            "offer_cost": None,
            "value_saved": expected_value_saved,
            "guardrail_ok": None,
        }), 200

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 422

    except Exception:
        app.logger.exception(
            "Campaign uplift calculation failed for %s",
            campaign_id
        )

        return jsonify({
            "error": "Could not calculate campaign uplift"
        }), 500
