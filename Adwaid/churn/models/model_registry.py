from extensions import db


class ModelRegistry(db.Model):

    __tablename__ = "model_registry"

    model_version = db.Column(
        db.String(50),
        primary_key=True
    )

    trained_at = db.Column(
        db.DateTime
    )

    auc_test = db.Column(
        db.Numeric(5, 4)
    )

    precision_top_decile = db.Column(
        db.Numeric(5, 4)
    )

    features = db.Column(
        db.JSON
    )

    file_path = db.Column(
        db.Text
    )

    def __repr__(self):
        return f"<ModelRegistry {self.model_version}>"