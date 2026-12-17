
import os

from flask import Flask
from sqlalchemy import URL

from churn.extensions import db
from churn.models.snapshot_feature import SnapshotFeatureModel
from churn.models.score import ScoreModel
from churn.models.journey_assignment import JourneyAssignmentModel
from churn.models.model_registry import ModelRegistryModel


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

db.init_app(app)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("Database tables created successfully!")
