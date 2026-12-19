from datetime import datetime, timezone
from pathlib import Path

from Adwaid.churn.app import app
from Adwaid.churn.extensions import db
from Adwaid.churn.models.model_registry import ModelRegistry

MODEL_VERSION = "lightgbm_v1"

ROOT = Path(__file__).resolve().parent
MODEL_PATH = ROOT / "data" / "churn_model.joblib"

AUC_TEST = 0.8162
MODEL_PRECISION = 0.6920
BASELINE_PRECISION = 0.5896

FEATURES = [
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "share_discount_orders_90d",
    "email_open_rate_90d",
    "app_sessions_30d",
]


def save_model_registry():
    if not MODEL_PATH.exists():
        print("Model file not found")
        return

    promotion_passed = MODEL_PRECISION >= BASELINE_PRECISION * 1.10
    if not promotion_passed:
        print("Promotion gate failed")
        return

    with app.app_context():
        existing = db.session.get(ModelRegistry, MODEL_VERSION)
        if existing:
            print("Model version already registered")
            return

        model = ModelRegistry(
            model_version=MODEL_VERSION,
            trained_at=datetime.now(timezone.utc).replace(tzinfo=None),
            auc_test=AUC_TEST,
            precision_top_decile=MODEL_PRECISION,
            features=FEATURES,
            file_path=str(MODEL_PATH),
        )

        try:
            db.session.add(model)
            db.session.commit()
            print("Model registered successfully!")
            print("Model Version:", MODEL_VERSION)
            print("AUC:", AUC_TEST)
            print("Precision:", MODEL_PRECISION)
        except Exception:
            db.session.rollback()
            raise


if __name__ == "__main__":
    save_model_registry()