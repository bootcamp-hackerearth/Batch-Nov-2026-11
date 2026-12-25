from flask import Flask

from Adwaid.churn.config import Config
from Adwaid.churn.extensions import db, migrate

from Adwaid.churn.models.snapshot_feature import SnapshotFeature
from Adwaid.churn.models.score import Score
from Adwaid.churn.models.journey_assignment import JourneyAssignment
from Adwaid.churn.models.model_registry import ModelRegistry

from Adwaid.churn.routes.trainingruns import trainingruns_bp
from Adwaid.churn.routes.metrics import metrics_bp
from Adwaid.churn.routes.campaigns import campaigns_bp
from Adwaid.churn.routes.uplift import uplift_bp


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate.init_app(app, db)

app.register_blueprint(trainingruns_bp)
app.register_blueprint(metrics_bp)
app.register_blueprint(campaigns_bp)
app.register_blueprint(uplift_bp)


@app.route("/")
def home():
    return "Running successfully. Use the API endpoints to interact with the churn model"


if __name__ == "__main__":
    app.run(debug=True)