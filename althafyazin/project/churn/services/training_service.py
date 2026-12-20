
import math
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import joblib

from sklearn.metrics import (
    roc_auc_score,
    average_precision_score
)

from churn.extensions import db
from churn.config import PROMOTION_LIFT

from churn.data.snapshot_db_loader import load_snapshot_data

from churn.models.train import (
    time_split,
    prepare_datasets,
    calculate_positive_class_weight
)

from churn.models.lightgbm_model import train_lightgbm
from churn.models.baseline import predict_baseline

from churn.models.model_registry import ModelRegistryModel
from churn.models.training_run import TrainingRunModel


MODEL_FEATURES = [
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "days_between_last_two_purchases",
    "share_discount_orders_90d",
    "categories_bought_365d",
    "email_open_rate_90d",
    "app_sessions_30d"
]


def evaluate_top_decile(data, score_column):

    if data.empty:
        raise ValueError(
            "Cannot evaluate an empty dataset."
        )

    top_count = math.ceil(len(data) * 0.10)

    top_decile = data.sort_values(
        by=[
            score_column,
            "recency_days",
            "frequency_365d",
            "customer_id"
        ],
        ascending=[False, False, True, True]
    ).head(top_count)

    precision = (
        top_decile["actual_churn"].sum() / top_count
    )

    return float(precision)


def execute_training(run_id):

    run = db.session.get(
        TrainingRunModel,
        run_id
    )

    if run is None:
        raise ValueError(
            "Training run not found."
        )

    run.status = "running"
    db.session.commit()

    try:

        # 1. Load persisted snapshots
        df = load_snapshot_data(run.train_end)

        # 2. Prepare chronological datasets
        # Also retrieve the training medians.
        (
            X_train,
            X_valid,
            X_test,
            y_train,
            y_valid,
            y_test,
            medians
        ) = prepare_datasets(
            df,
            train_end=run.train_end,
            train_months=6,
            valid_months=run.valid_months,
            test_months=run.test_months,
            return_medians=True
        )

        # 3. Verify feature columns
        if list(X_train.columns) != MODEL_FEATURES:
            raise ValueError(
                "Training features do not match MODEL_FEATURES."
            )

        if (
            list(X_valid.columns) != MODEL_FEATURES
            or list(X_test.columns) != MODEL_FEATURES
        ):
            raise ValueError(
                "Validation or test features do not match MODEL_FEATURES."
            )

        # 4. Check target classes
        if y_train.nunique() < 2:
            raise ValueError(
                "Training dataset must contain both churn classes."
            )

        if y_valid.nunique() < 2:
            raise ValueError(
                "Validation dataset must contain both churn classes."
            )

        if y_test.nunique() < 2:
            raise ValueError(
                "Test dataset must contain both churn classes."
            )

        # 5. Calculate positive class weight
        scale_pos_weight = calculate_positive_class_weight(
            y_train
        )

        # 6. Train LightGBM
        model = train_lightgbm(
            X_train,
            y_train,
            X_valid,
            y_valid,
            scale_pos_weight
        )

        # 7. Generate test predictions
        probabilities = model.predict_proba(
            X_test,
            num_iteration=model.best_iteration_
        )[:, 1]

        test_auc = roc_auc_score(
            y_test,
            probabilities
        )

        pr_auc = average_precision_score(
            y_test,
            probabilities
        )

        # 8. Get original test records
        _, _, test = time_split(
            df,
            train_end=run.train_end,
            train_months=6,
            valid_months=run.valid_months,
            test_months=run.test_months
        )

        comparison = test[
            [
                "customer_id",
                "recency_days",
                "frequency_365d",
                "label_churn"
            ]
        ].copy().reset_index(drop=True)

        comparison = comparison.rename(
            columns={
                "label_churn": "actual_churn"
            }
        )

        comparison["actual_churn"] = (
            comparison["actual_churn"].astype(int)
        )

        comparison["lightgbm_probability"] = probabilities

        # 9. Generate baseline predictions
        comparison["baseline_prediction"] = comparison.apply(
            lambda row: predict_baseline(
                row["recency_days"],
                row["frequency_365d"]
            ),
            axis=1
        ).astype(int)

        # 10. Calculate top-decile precision
        lightgbm_precision = evaluate_top_decile(
            comparison,
            "lightgbm_probability"
        )

        baseline_precision = evaluate_top_decile(
            comparison,
            "baseline_prediction"
        )

        required_precision = (
            baseline_precision * PROMOTION_LIFT
        )

        promotion_met = (
            lightgbm_precision >= required_precision
        )

        # 11. Save model and preprocessing information
        model_version = str(uuid4())

        model_directory = (
            Path(__file__).resolve().parents[2]
            / "trained_models"
        )

        model_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        model_path = (
            model_directory
            / f"{model_version}.joblib"
        )

        model_bundle = {
            "model": model,
            "medians": medians,
            "features": MODEL_FEATURES
        }

        joblib.dump(
            model_bundle,
            model_path
        )

        # 12. Register model
        registry = ModelRegistryModel(
            model_version=model_version,
            trained_at=datetime.now(timezone.utc),
            auc_test=test_auc,
            precision_top_decile=lightgbm_precision,
            baseline_precision_top_decile=baseline_precision,
            features=MODEL_FEATURES,
            file_path=str(model_path)
        )

        db.session.add(registry)

        # 13. Update training run status
        run.status = "completed"

        db.session.commit()

        return {
            "model_version": model_version,
            "auc_test": test_auc,
            "pr_auc": pr_auc,
            "precision_top_decile": lightgbm_precision,
            "baseline_precision_top_decile": baseline_precision,
            "required_precision": required_precision,
            "promotion_requirement_met": promotion_met,
            "best_iteration": model.best_iteration_,
            "training_records": len(X_train),
            "validation_records": len(X_valid),
            "test_records": len(X_test)
        }

    except Exception:

        db.session.rollback()

        run = db.session.get(
            TrainingRunModel,
            run_id
        )

        if run is not None:
            run.status = "failed"
            db.session.commit()

        raise
