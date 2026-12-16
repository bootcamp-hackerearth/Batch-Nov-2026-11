from flask import Flask
from models.snapshot_feature import SnapshotFeature
from models.score import Score
from models.journey_assignment import JourneyAssignment
from models.model_registry import ModelRegistry
from config import Config
from routes.trainingruns import trainingruns_bp
from routes.metrics import metrics_bp
from routes.campaigns import campaigns_bp
from routes.uplift import uplift_bp
from extensions import db

app = Flask(__name__)

app.config.from_object(Config)

app.register_blueprint(trainingruns_bp)
app.register_blueprint(metrics_bp)
app.register_blueprint(campaigns_bp)
app.register_blueprint(uplift_bp)
db.init_app(app)


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return "Churn_db Running"


if __name__ == "__main__":
    app.run(debug=True)