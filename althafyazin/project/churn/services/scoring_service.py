
from datetime import date
from pathlib import Path

import joblib

from sqlalchemy import desc, select

from churn.extensions import db

from churn.models.model_registry import ModelRegistryModel
from churn.models.score import ScoreModel

from churn.data.scoring_snapshot_loader import (
    load_latest_customer_snapshots
)

from churn.scoring.score import score_customers


def execute_scoring(score_date=None):
    """
    Generate churn scores for active customers using
    the latest registered LightGBM model.

    Scores and condition-based reason categories are
    saved into the existing score table.
    """

    if score_date is None:
        score_date = date.today()

    # 1. Load the latest registered model.
    registry = db.session.execute(
        select(ModelRegistryModel)
        .order_by(
            desc(ModelRegistryModel.trained_at)
        )
        .limit(1)
    ).scalar_one_or_none()

    if registry is None:
        raise ValueError(
            "No trained model is registered."
        )

    # 2. Verify model artifact path.
    model_path = Path(registry.file_path)

    if not model_path.is_file():
        raise FileNotFoundError(
            f"Model artifact not found: {model_path}"
        )

    # 3. Load model bundle.
    bundle = joblib.load(model_path)

    required_keys = {
        "model",
        "medians",
        "features"
    }

    if not isinstance(bundle, dict):
        raise ValueError(
            "Invalid model bundle format."
        )

    if not required_keys.issubset(bundle):
        raise ValueError(
            "Model bundle is missing required components."
        )

    model = bundle["model"]
    medians = bundle["medians"]
    features = bundle["features"]

    if not features:
        raise ValueError(
            "Model bundle contains no feature names."
        )

    # 4. Load latest active customer snapshots.
    customers = load_latest_customer_snapshots()

    if not customers:
        return {
            "model_version": registry.model_version,
            "score_date": score_date.isoformat(),
            "customers_processed": 0,
            "scores_saved": 0
        }

    # 5. Generate predictions, reasons and categories.
    scores = score_customers(
        customers=customers,
        score_date=score_date,
        model=model,
        medians=medians,
        features=features,
        model_version=registry.model_version
    )

    # 6. Convert Score objects into database records.
    for score in scores:

        score_record = ScoreModel(
            customer_id=score.customer_id,
            score_date=score.score_date,
            model_version=score.model_version,
            churn_probability=score.churn_probability,
            reason_1=score.reason_1,
            reason_2=score.reason_2,
            reason_3=score.reason_3,
            top_reason_category=score.top_reason_category
        )

        # Insert new records or update records
        # with the same composite primary key.
        db.session.merge(score_record)

    # 7. Persist all scores.
    db.session.commit()

    return {
        "model_version": registry.model_version,
        "score_date": score_date.isoformat(),
        "customers_processed": len(customers),
        "scores_saved": len(scores)
    }
