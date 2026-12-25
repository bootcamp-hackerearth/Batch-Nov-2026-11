
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask
from sqlalchemy import URL

from churn.extensions import db, migrate

from flask import Flask, render_template


def create_app(test_config=None):

    load_dotenv(
        Path(__file__).resolve().parent.parent / ".env"
    )

    app = Flask(__name__)

    database_url = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "churn_prediction")
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)

    # Import all models for migration discovery
    from churn import models

    # Initialize Flask-Migrate
    migrate.init_app(app, db)

    from churn.api.training_runs import training_runs_bp
    from churn.api.customer_scores import customer_scores_bp
    from churn.api.model_metrics import model_metrics_bp
    from churn.api.campaigns import campaigns_bp
    from churn.api.scoring import scoring_bp

    app.register_blueprint(
        training_runs_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        customer_scores_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        model_metrics_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        campaigns_bp,
        url_prefix="/api/v1"
    )

    app.register_blueprint(
        scoring_bp,
        url_prefix="/api/v1"
    )

    @app.get("/")
    def home():
        return render_template("base.html")

    return app
