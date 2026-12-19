from Adwaid.churn.extensions import db


class ModelRegistry(db.Model):
    __tablename__ = "model_registry"

    model_version = db.Column(db.String(64), primary_key=True)
    trained_at = db.Column(db.DateTime, nullable=False)
    auc_test = db.Column(db.Numeric(6, 4), nullable=False)
    precision_top_decile = db.Column(db.Numeric(6, 4), nullable=False)
    features = db.Column(db.JSON, nullable=False)
    file_path = db.Column(db.String(512), nullable=False)