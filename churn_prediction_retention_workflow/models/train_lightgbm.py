
import sys
import json
from pathlib import Path
from math import ceil
from datetime import datetime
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

# =========================================
# 1. PROJECT CONFIGURATION
# =========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from models.train import time_split_data
from models.baseline import predict_baseline_churn
from models.model_registry import ModelRegistry
from models.promotion import evaluate_promotion

DATA_DIR = PROJECT_DIR / "data"
MODELS_DIR = PROJECT_DIR / "models"
REPORTING_DIR = PROJECT_DIR / "reporting"

DATASET_PATH = DATA_DIR / "customer_snapshot_dataset.csv"
MODEL_PATH = MODELS_DIR / "lightgbm_churn_model.pkl"
REGISTRY_PATH = MODELS_DIR / "model_registry.json"
METRICS_PATH = REPORTING_DIR / "lightgbm_training_metrics.json"

TRAIN_END = "2025-10-01"
VALID_MONTHS = 2
TEST_MONTHS = 2

RANDOM_SEED = 42
PROMOTION_LIFT = 1.10
CLASSIFICATION_THRESHOLD = 0.60

FEATURE_COLUMNS = [
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "days_between_last_two_purchases",
    "share_discount_orders_90d",
    "categories_bought_365d",
    "email_open_rate_90d",
    "app_sessions_30d",
    "loyalty_points_balance",
]

TARGET_COLUMN = "label_churn"


# =========================================
# 2. TOP-DECILE PRECISION
# =========================================

def calculate_top_decile_precision(
    y_true,
    scores,
    secondary_sort=None,
):
    results = pd.DataFrame({
        "actual": list(y_true),
        "score": list(scores),
    })

    if secondary_sort is not None:
        results["secondary_sort"] = list(secondary_sort)

        results = results.sort_values(
            ["score", "secondary_sort"],
            ascending=[False, False],
            kind="mergesort",
        )
    else:
        results = results.sort_values(
            "score",
            ascending=False,
            kind="mergesort",
        )

    top_count = ceil(len(results) * 0.10)
    top_customers = results.head(top_count)

    return float(top_customers["actual"].mean())


# =========================================
# 3. SAVE JSON FILE
# =========================================

def save_json(data, file_path):
    file_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            default=str,
        )


# =========================================
# 4. MAIN TRAINING PIPELINE
# =========================================

def main():

    print("=" * 60)
    print("LIGHTGBM CHURN MODEL TRAINING")
    print("=" * 60)

    # -------------------------------------
    # LOAD DATASET
    # -------------------------------------

    print("\n1. Loading dataset...")

    data = pd.read_csv(DATASET_PATH)

    data["snapshot_date"] = pd.to_datetime(
        data["snapshot_date"]
    )

    print("Dataset shape:", data.shape)

    required_columns = (
        FEATURE_COLUMNS
        + [TARGET_COLUMN, "snapshot_date", "customer_id"]
    )

    missing_columns = set(required_columns) - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    if data[TARGET_COLUMN].isna().any():
        raise ValueError("Target contains missing values.")

    if not set(data[TARGET_COLUMN].unique()).issubset(
        {0, 1, False, True}
    ):
        raise ValueError("Target must contain only binary labels.")

    if data[FEATURE_COLUMNS].isna().all().any():
        raise ValueError(
            "At least one feature contains only missing values."
        )

    # -------------------------------------
    # TIME-BASED SPLIT
    # -------------------------------------

    print("\n2. Splitting dataset by time...")

    train, valid, test = time_split_data(
        data,
        train_end=TRAIN_END,
        valid_months=VALID_MONTHS,
        test_months=TEST_MONTHS,
    )

    if train.empty or valid.empty or test.empty:
        raise ValueError("One or more data splits are empty.")

    print("Training records:", len(train))
    print("Validation records:", len(valid))
    print("Testing records:", len(test))

    print(
        "Training period:",
        train["snapshot_date"].min().date(),
        "to",
        train["snapshot_date"].max().date(),
    )

    print(
        "Validation period:",
        valid["snapshot_date"].min().date(),
        "to",
        valid["snapshot_date"].max().date(),
    )

    print(
        "Testing period:",
        test["snapshot_date"].min().date(),
        "to",
        test["snapshot_date"].max().date(),
    )

    # -------------------------------------
    # PREPARE FEATURES
    # -------------------------------------

    print("\n3. Preparing model features...")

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

    weight_pos = negative_count / positive_count

    print("Negative customers:", negative_count)
    print("Positive customers:", positive_count)
    print("Positive class weight:", round(weight_pos, 4))

    # -------------------------------------
    # TRAIN LIGHTGBM
    # -------------------------------------

    print("\n4. Training LightGBM classifier...")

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
        eval_X=X_valid,
        eval_y=y_valid,
        eval_metric="auc",
        callbacks=[
            lgb.early_stopping(
                stopping_rounds=15,
                verbose=True,
            ),
            lgb.log_evaluation(10),
        ],
    )

    best_iteration = model.best_iteration_

    print("Best iteration:", best_iteration)

    # -------------------------------------
    # MODEL EVALUATION
    # -------------------------------------

    print("\n5. Evaluating LightGBM on test data...")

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

    model_top_decile_precision = calculate_top_decile_precision(
        y_test,
        model_probabilities,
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
    print("Average precision:", round(average_precision, 4))

    print(
        "Model top-decile precision:",
        round(model_top_decile_precision, 4),
    )

    print("Classification threshold:", CLASSIFICATION_THRESHOLD)

    print(
        "Classification precision:",
        round(classification_precision, 4),
    )

    print(
        "Classification recall:",
        round(classification_recall, 4),
    )

    # -------------------------------------
    # BASELINE EVALUATION
    # -------------------------------------

    print("\n6. Evaluating baseline model...")

    baseline_results = predict_baseline_churn(test)

    baseline_scores = (
        baseline_results["baseline_churn_prediction"]
        .astype(int)
    )

    baseline_secondary_sort = (
        test["recency_days"]
        / (test["frequency_365d"] + 1)
    )

    baseline_top_decile_precision = calculate_top_decile_precision(
        y_test,
        baseline_scores,
        secondary_sort=baseline_secondary_sort,
    )

    print(
        "Baseline top-decile precision:",
        round(baseline_top_decile_precision, 4),
    )

    # -------------------------------------
    # MODEL PROMOTION DECISION
    # -------------------------------------

    print("\n7. Applying model promotion rule...")

    promotion_result = evaluate_promotion(
        model_precision=model_top_decile_precision,
        baseline_precision=baseline_top_decile_precision,
        required_lift=PROMOTION_LIFT,
    )

    required_precision = promotion_result["required_precision"]
    promotion_lift = promotion_result["promotion_lift"]
    promoted = promotion_result["promoted"]

    print(
        "Required model precision:",
        round(required_precision, 4),
    )

    print(
        "Actual model precision:",
        round(model_top_decile_precision, 4),
    )

    print(
        "Precision lift:",
        round(promotion_lift, 4)
        if promotion_lift is not None
        else "Undefined",
    )

    print(
        "Promotion decision:",
        "ACCEPTED" if promoted else "REJECTED",
    )

    # -------------------------------------
    # SAVE MODEL
    # -------------------------------------

    print("\n8. Saving model...")

    MODELS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    joblib.dump(model, MODEL_PATH)

    print("Model saved:", MODEL_PATH)

    # -------------------------------------
    # SAVE MODEL REGISTRY
    # -------------------------------------

    print("\n9. Updating model registry...")

    registry = ModelRegistry(
        model_version="lightgbm_v1",
        trained_at=datetime.now(),
        auc_test=Decimal(str(round(auc_test, 6))),
        precision_top_decile=Decimal(
            str(round(model_top_decile_precision, 6))
        ),
        features={
            "feature_columns": FEATURE_COLUMNS,
            "best_iteration": best_iteration,
            "scale_pos_weight": round(weight_pos, 6),
            "baseline_precision_top_decile": round(
                baseline_top_decile_precision, 6
            ),
            "promotion_lift": (
                round(promotion_lift, 6)
                if promotion_lift is not None
                else None
            ),
            "promoted": bool(promoted),
        },
        file_path=str(MODEL_PATH),
    )

    registry_data = {
        "model_version": registry.model_version,
        "trained_at": registry.trained_at.isoformat(),
        "auc_test": str(registry.auc_test),
        "precision_top_decile": str(
            registry.precision_top_decile
        ),
        "features": registry.features,
        "file_path": registry.file_path,
    }

    save_json(registry_data, REGISTRY_PATH)

    print("Registry saved:", REGISTRY_PATH)

    # -------------------------------------
    # SAVE METRICS REPORT
    # -------------------------------------

    metrics = {
        "model_version": "lightgbm_v1",
        "trained_at": datetime.now().isoformat(),
        "dataset_records": len(data),
        "train_records": len(train),
        "validation_records": len(valid),
        "test_records": len(test),
        "test_auc": round(float(auc_test), 6),
        "average_precision": round(
            float(average_precision), 6
        ),
        "model_top_decile_precision": round(
            model_top_decile_precision, 6
        ),
        "baseline_top_decile_precision": round(
            baseline_top_decile_precision, 6
        ),
        "required_precision": round(
            required_precision, 6
        ),
        "promotion_lift": (
            round(promotion_lift, 6)
            if promotion_lift is not None
            else None
        ),
        "classification_threshold": CLASSIFICATION_THRESHOLD,
        "classification_precision": round(
            float(classification_precision), 6
        ),
        "classification_recall": round(
            float(classification_recall), 6
        ),
        "promoted": bool(promoted),
        "best_iteration": best_iteration,
        "feature_columns": FEATURE_COLUMNS,
    }

    save_json(metrics, METRICS_PATH)

    print("Metrics report saved:", METRICS_PATH)

    # -------------------------------------
    # COMPLETION
    # -------------------------------------

    print("\n" + "=" * 60)
    print("LIGHTGBM TRAINING COMPLETED!")
    print("=" * 60)


if __name__ == "__main__":
    main()
    