from flask import Flask

from config import Config
from extensions import db

from models.snapshot_feature import SnapshotFeature
from models.score import Score
from models.journey_assignment import JourneyAssignment
from models.model_registry import ModelRegistry

from routes.trainingruns import trainingruns_bp
from routes.metrics import metrics_bp
from routes.campaigns import campaigns_bp
from routes.uplift import uplift_bp


app = Flask(__name__)

app.config.from_object(Config)

db.init_app(app)

app.register_blueprint(trainingruns_bp)
app.register_blueprint(metrics_bp)
app.register_blueprint(campaigns_bp)
app.register_blueprint(uplift_bp)


@app.route("/")
def home():
    return "Churn DB Running"


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)