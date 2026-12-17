
from datetime import datetime
from decimal import Decimal

from churn.create_tables import app
from churn.extensions import db
from churn.models.model_registry import ModelRegistryModel


with app.app_context():

    model = ModelRegistryModel(
        model_version="v1",
        trained_at=datetime(2026, 12, 17, 10, 30),
        auc_test=Decimal("0.8500"),
        precision_top_decile=Decimal("0.7500"),
        features=[
            "recency_days",
            "frequency_365d",
            "monetary_365d"
        ],
        file_path="models/churn_model_v1.pkl"
    )

    db.session.add(model)
    db.session.commit()

    print("Model inserted successfully!")

    result = db.session.get(
        ModelRegistryModel,
        "v1"
    )

    print("Model version:", result.model_version)
    print("AUC:", result.auc_test)
    print("Features:", result.features)
    print("File path:", result.file_path)

    db.session.delete(result)
    db.session.commit()

    print("Test record deleted successfully!")
