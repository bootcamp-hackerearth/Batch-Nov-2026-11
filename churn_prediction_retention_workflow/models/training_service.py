
import uuid
from datetime import datetime
from pathlib import Path
from decimal import Decimal

import joblib
import lightgbm as lgb
import pandas as pd

from sklearn.metrics import (
    roc_auc_score,
    average_precision_score,
    precision_score,
    recall_score,
)

from models.train import time_split_data
from models.baseline import predict_baseline_churn

from models.train_lightgbm import (
    calculate_top_decile_precision,
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    RANDOM_SEED,
    PROMOTION_LIFT,
    CLASSIFICATION_THRESHOLD,
    MODELS_DIR,
    REPORTING_DIR,
    save_json,
)

from models.promotion import evaluate_promotion

from database.connection import SessionLocal
from database.model_registry_model import ModelRegistryModel


PROJECT_DIR = Path(__file__).resolve().parents[1]

# Use the dataset generated from MySQL.
DATASET_PATH = (
    PROJECT_DIR
    / "data"
    / "customer_snapshot_dataset_mysql.csv"
)


def train_model(
    train_end: str,
    valid_months: int = 2,
    test_months: int = 2,
    run_id: str | None = None,
):
    if run_id is None:
        run_id = uuid.uuid4().hex[:12]

    model_version = f"lightgbm_{run_id}"

    model_path = MODELS_DIR / f"{model_version}.pkl"
    metrics_path = REPORTING_DIR / f"{model_version}_metrics.json"

    trained_at = datetime.now()

    # -------------------------------------
    # 1. LOAD AND VALIDATE DATASET
    # -------------------------------------

    print("Loading MySQL-generated dataset...")

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"MySQL dataset not found: {DATASET_PATH}"
        )

    data = pd.read_csv(DATASET_PATH)

    data["snapshot_date"] = pd.to_datetime(
        data["snapshot_date"],
        errors="raise",
    )

    required_columns = (
        FEATURE_COLUMNS
        + [
            TARGET_COLUMN,
            "snapshot_date",
            "customer_id",
        ]
    )

    missing_columns = set(required_columns) - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    if data[TARGET_COLUMN].isna().any():
        raise ValueError(
            "Target contains missing values."
        )

    if not set(data[TARGET_COLUMN].unique()).issubset(
        {0, 1, False, True}
    ):
        raise ValueError(
            "Target must contain only binary labels."
        )

    if data[FEATURE_COLUMNS].isna().all().any():
        raise ValueError(
            "At least one training feature contains only missing values."
        )

    if data.duplicated(
        subset=["customer_id", "snapshot_date"]
    ).any():
        raise ValueError(
            "Duplicate customer-snapshot records found."
        )

    print("Dataset shape:", data.shape)
    print("Training features:", FEATURE_COLUMNS)

        # -------------------------------------
    # 2. TIME-BASED DATA SPLIT
    # -------------------------------------

    print("\nSplitting dataset by time...")

    train, valid, test = time_split_data(
        data,
        train_end=train_end,
        valid_months=valid_months,
        test_months=test_months,
        purge_days=90,
    )

    if train.empty or valid.empty or test.empty:
        raise ValueError(
            "One or more data splits are empty."
        )

    print("Training records:", len(train))
    print("Validation records:", len(valid))
    print("Testing records:", len(test))


    # -------------------------------------
    # 3. PREPARE MODEL FEATURES
    # -------------------------------------

    X_train = train[FEATURE_COLUMNS]
    y_train = train[TARGET_COLUMN].astype(int)

    X_valid = valid[FEATURE_COLUMNS]
    y_valid = valid[TARGET_COLUMN].astype(int)

    X_test = test[FEATURE_COLUMNS]
    y_test = test[TARGET_COLUMN].astype(int)

    negative_count = int((y_train == 0).sum())
    positive_count = int((y_train == 1).sum())

    if positive_count == 0 or negative_count == 0:
        raise ValueError(
            "Training data must contain both target classes."
        )

    if y_valid.nunique() < 2:
        raise ValueError(
            "Validation data must contain both target classes."
        )

    if y_test.nunique() < 2:
        raise ValueError(
            "Testing data must contain both target classes."
        )

    weight_pos = negative_count / positive_count

    print("Negative customers:", negative_count)
    print("Positive customers:", positive_count)
    print("Positive class weight:", round(weight_pos, 4))

    # -------------------------------------
    # 4. TRAIN LIGHTGBM MODEL
    # -------------------------------------

    print("\nTraining LightGBM classifier...")

    model = lgb.LGBMClassifier(
        objective="binary",
        n_estimators=100,
        learning_rate=0.05,
        num_leaves=15,
        max_depth=-1,
        scale_pos_weight=weight_pos,
        random_state=RANDOM_SEED,
        n_jobs=-1,
        verbosity=-1,
    )

    model.fit(
        X_train,
        y_train,
        eval_set=[(X_valid, y_valid)],
        eval_metric="auc",
        callbacks=[
            lgb.early_stopping(
                stopping_rounds=15,
                verbose=False,
            ),
        ],
    )

    best_iteration = model.best_iteration_

    print("Best iteration:", best_iteration)

    # -------------------------------------
    # 5. EVALUATE MODEL
    # -------------------------------------

    print("\nEvaluating model...")

    model_probabilities = model.predict_proba(
        X_test
    )[:, 1]

    model_predictions = (
        model_probabilities >= CLASSIFICATION_THRESHOLD
    ).astype(int)

    auc_test = roc_auc_score(
        y_test,
        model_probabilities,
    )

    average_precision = average_precision_score(
        y_test,
        model_probabilities,
    )

    model_top_decile_precision = (
        calculate_top_decile_precision(
            y_test,
            model_probabilities,
        )
    )

    classification_precision = precision_score(
        y_test,
        model_predictions,
        zero_division=0,
    )

    classification_recall = recall_score(
        y_test,
        model_predictions,
        zero_division=0,
    )

    print("Test AUC:", round(auc_test, 4))
    print(
        "Average precision:",
        round(average_precision, 4),
    )
    print(
        "Model top-decile precision:",
        round(model_top_decile_precision, 4),
    )
    print(
        "Classification precision:",
        round(classification_precision, 4),
    )
    print(
        "Classification recall:",
        round(classification_recall, 4),
    )

    # -------------------------------------
    # 6. EVALUATE BASELINE MODEL
    # -------------------------------------

    print("\nEvaluating baseline model...")

    baseline_results = predict_baseline_churn(test)

    baseline_scores = (
        baseline_results[
            "baseline_churn_prediction"
        ].astype(int)
    )

    baseline_secondary_sort = (
        test["recency_days"]
        / (test["frequency_365d"] + 1)
    )

    baseline_top_decile_precision = (
        calculate_top_decile_precision(
            y_test,
            baseline_scores,
            secondary_sort=baseline_secondary_sort,
        )
    )

    print(
        "Baseline top-decile precision:",
        round(baseline_top_decile_precision, 4),
    )

    # -------------------------------------
    # 7. MODEL PROMOTION DECISION
    # -------------------------------------

    print("\nApplying promotion rule...")

    promotion_result = evaluate_promotion(
        model_precision=model_top_decile_precision,
        baseline_precision=baseline_top_decile_precision,
        required_lift=PROMOTION_LIFT,
    )

    promoted = promotion_result["promoted"]
    promotion_lift = promotion_result["promotion_lift"]

    print(
        "Promotion decision:",
        "ACCEPTED" if promoted else "REJECTED",
    )

    # -------------------------------------
    # 8. SAVE CANDIDATE MODEL
    # -------------------------------------

    print("\nSaving candidate model...")

    MODELS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    REPORTING_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    joblib.dump(model, model_path)

    print("Model saved:", model_path)

    # -------------------------------------
    # 9. SAVE METRICS REPORT
    # -------------------------------------

    metrics = {
        "run_id": run_id,
        "model_version": model_version,
        "trained_at": trained_at.isoformat(),
        "dataset_path": str(DATASET_PATH),
        "dataset_records": len(data),
        "train_records": len(train),
        "validation_records": len(valid),
        "test_records": len(test),
        "auc_test": round(float(auc_test), 4),
        "average_precision": round(
            float(average_precision), 4
        ),
        "precision_top_decile": round(
            model_top_decile_precision, 4
        ),
        "baseline_precision_top_decile": round(
            baseline_top_decile_precision, 4
        ),
        "promotion_lift": (
            round(promotion_lift, 4)
            if promotion_lift is not None
            else None
        ),
        "promoted": bool(promoted),
        "best_iteration": int(best_iteration),
        "feature_columns": FEATURE_COLUMNS,
    }

    save_json(
        metrics,
        metrics_path,
    )

    print("Metrics saved:", metrics_path)

    # -------------------------------------
    # 10. REGISTER MODEL IN MYSQL
    # -------------------------------------

    print("\nRegistering model in MySQL...")

    registry_record = ModelRegistryModel(
        model_version=model_version,
        trained_at=trained_at,
        auc_test=Decimal(
            str(round(float(auc_test), 4))
        ),
        precision_top_decile=Decimal(
            str(round(model_top_decile_precision, 4))
        ),
        features={
            "feature_columns": FEATURE_COLUMNS,
            "best_iteration": int(best_iteration),
            "scale_pos_weight": round(weight_pos, 4),
            "baseline_precision_top_decile": round(
                baseline_top_decile_precision, 4
            ),
            "promoted": bool(promoted),
        },
        file_path=str(model_path),
    )

    with SessionLocal() as session:
        session.add(registry_record)
        session.commit()

    print("Model registered successfully.")

    # -------------------------------------
    # 11. RETURN RESULTS
    # -------------------------------------

    return metrics
