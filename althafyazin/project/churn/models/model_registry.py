
from churn.extensions import db


class ModelRegistryModel(db.Model):

    __tablename__ = "model_registry"

    model_version = db.Column(
        db.String(64),
        primary_key=True
    )

    trained_at = db.Column(
        db.DateTime,
        nullable=False
    )

    auc_test = db.Column(
        db.Numeric(5, 4)
    )

    precision_top_decile = db.Column(
        db.Numeric(5, 4)
    )

    baseline_precision_top_decile = db.Column(
        db.Numeric(5, 4)
    )

    features = db.Column(
        db.JSON
    )

    file_path = db.Column(
        db.Text
    )
