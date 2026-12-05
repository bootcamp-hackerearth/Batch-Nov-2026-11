
import sys
import json
from pathlib import Path
from datetime import datetime
from math import ceil

import joblib
import lightgbm as lgb
import pandas as pd

from sklearn.metrics import roc_auc_score, average_precision_score

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from models.train import time_split_data
from models.baseline import predict_baseline_churn


DATA_PATH = PROJECT_DIR / "data" / "customer_snapshot_dataset.csv"

MODEL_PATH = (
    PROJECT_DIR / "models" / "lightgbm_transaction_only.pkl"
)

METRICS_PATH = (
    PROJECT_DIR / "reporting" / "lightgbm_transaction_only_metrics.json"
)

TRAIN_END = "2025-10-01"

# Only transaction-derived features are used.
FEATURES = [
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "days_between_last_two_purchases",
    "share_discount_orders_90d",
    "categories_bought_365d",
]

TARGET = "label_churn"


def top_decile_precision(y_true, scores, tie_breaker):

    results = pd.DataFrame({
        "actual": list(y_true),
        "score": list(scores),
        "tie_breaker": list(tie_breaker),
    })

    results = results.sort_values(
        ["score", "tie_breaker"],
        ascending=[False, False],
        kind="mergesort",
    )

    count = ceil(len(results) * 0.10)

    return float(results.head(count)["actual"].mean())


def evaluate_scores(y_true, scores, tie_breaker):

    return {
        "auc": float(roc_auc_score(y_true, scores)),
        "average_precision": float(
            average_precision_score(y_true, scores)
        ),
        "top_decile_precision": top_decile_precision(
            y_true, scores, tie_breaker
        ),
    }


def main():

    print("=" * 65)
    print("TRANSACTION-ONLY LIGHTGBM MODEL EXPERIMENT")
    print("=" * 65)

    # 1. Load dataset
    print("\n1. Loading dataset...")

    data = pd.read_csv(DATA_PATH)

    data["snapshot_date"] = pd.to_datetime(
        data["snapshot_date"]
    )

    required_columns = FEATURES + [TARGET, "snapshot_date",
                                   "customer_id"]

    missing = set(required_columns) - set(data.columns)

    if missing:
        raise ValueError(
            f"Dataset is missing columns: {missing}"
        )

    if data[FEATURES].isna().all().any():
        raise ValueError("At least one feature contains only missing values.")

    # 2. Chronological split
    train, valid, test = time_split_data(
        data,
        train_end=TRAIN_END,
        valid_months=2,
        test_months=2,
    )

    if train.empty or valid.empty or test.empty:
        raise ValueError("A data split is empty.")

    X_train = train[FEATURES]
    y_train = train[TARGET].astype(int)

    X_valid = valid[FEATURES]
    y_valid = valid[TARGET].astype(int)

    X_test = test[FEATURES]
    y_test = test[TARGET].astype(int)

    if any(
        labels.nunique() != 2
        for labels in [y_train, y_valid, y_test]
    ):
        raise ValueError(
            "Every split must contain both target classes."
        )

    valid_tie = (
        valid["recency_days"] /
        (valid["frequency_365d"] + 1)
    )

    test_tie = (
        test["recency_days"] /
        (test["frequency_365d"] + 1)
    )

    print("Training rows:", len(train))
    print("Validation rows:", len(valid))
    print("Test rows:", len(test))
    print("Features used:", len(FEATURES))

    # 3. Model configurations
    configurations = [
        {
            "name": "small_regularized",
            "num_leaves": 7,
            "min_child_samples": 50,
            "learning_rate": 0.03,
            "reg_lambda": 2.0,
        },
        {
            "name": "medium_regularized",
            "num_leaves": 15,
            "min_child_samples": 50,
            "learning_rate": 0.03,
            "reg_lambda": 2.0,
        },
        {
            "name": "large_regularized",
            "num_leaves": 31,
            "min_child_samples": 100,
            "learning_rate": 0.03,
            "reg_lambda": 5.0,
        },
        {
            "name": "extra_regularized",
            "num_leaves": 7,
            "min_child_samples": 100,
            "learning_rate": 0.02,
            "reg_lambda": 10.0,
        },
    ]

    print("\n2. Training candidate models...")

    candidate_results = []
    trained_models = {}

    for config in configurations:

        name = config["name"]

        print(f"\nTraining: {name}")

        model = lgb.LGBMClassifier(
            objective="binary",
            n_estimators=800,
            num_leaves=config["num_leaves"],
            min_child_samples=config["min_child_samples"],
            learning_rate=config["learning_rate"],
            reg_lambda=config["reg_lambda"],
            random_state=42,
            n_jobs=-1,
            verbosity=-1,
        )

        model.fit(
            X_train,
            y_train,
            eval_set=[(X_valid, y_valid)],
            eval_metric="auc",
            callbacks=[
                lgb.early_stopping(50, verbose=False),
                lgb.log_evaluation(0),
            ],
        )

        valid_scores = model.predict_proba(X_valid)[:, 1]

        metrics = evaluate_scores(
            y_valid,
            valid_scores,
            valid_tie,
        )

        result = {
            "name": name,
            **metrics,
            "best_iteration": int(
                model.best_iteration_ or 800
            ),
            "number_of_trees": int(
                model.booster_.num_trees()
            ),
            "parameters": config,
        }

        candidate_results.append(result)
        trained_models[name] = model

        print(
            "Validation AUC:", round(metrics["auc"], 4),
            "| AP:", round(metrics["average_precision"], 4),
            "| Top-decile precision:",
            round(metrics["top_decile_precision"], 4),
            "| Trees:", model.booster_.num_trees(),
        )

    # 4. Select the best validation candidate
    candidate_results.sort(
        key=lambda item: (
            item["top_decile_precision"],
            item["average_precision"],
            item["auc"],
        ),
        reverse=True,
    )

    winner_name = candidate_results[0]["name"]
    winner = trained_models[winner_name]

    print("\n3. Selected model:", winner_name)

    # 5. Test evaluation
    print("\n4. Evaluating on unseen chronological test period...")

    test_scores = winner.predict_proba(X_test)[:, 1]

    test_metrics = evaluate_scores(
        y_test,
        test_scores,
        test_tie,
    )

    baseline_results = predict_baseline_churn(test)

    baseline_scores = (
        baseline_results["baseline_churn_prediction"]
        .astype(int)
    )

    baseline_metrics = evaluate_scores(
        y_test,
        baseline_scores,
        test_tie,
    )

    required_precision = (
        baseline_metrics["top_decile_precision"] * 1.10
    )

    promoted = (
        test_metrics["top_decile_precision"]
        >= required_precision
    )

    print("\nSELECTED MODEL TEST RESULTS")

    print("AUC:", round(test_metrics["auc"], 4))
    print(
        "Average precision:",
        round(test_metrics["average_precision"], 4)
    )
    print(
        "Top-decile precision:",
        round(test_metrics["top_decile_precision"], 4)
    )

    print("\nBASELINE TEST RESULTS")

    print("AUC:", round(baseline_metrics["auc"], 4))
    print(
        "Average precision:",
        round(baseline_metrics["average_precision"], 4)
    )
    print(
        "Top-decile precision:",
        round(baseline_metrics["top_decile_precision"], 4)
    )

    print(
        "\nRequired top-decile precision:",
        round(required_precision, 4)
    )

    print(
        "Promotion criterion:",
        "PASSED" if promoted else "NOT PASSED"
    )

    # 6. Save separate experimental model
    print("\n5. Saving transaction-only model...")

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    METRICS_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    joblib.dump(winner, MODEL_PATH)

    report = {
        "experiment": "transaction_only_lightgbm",
        "created_at": datetime.now().isoformat(),
        "selected_candidate": winner_name,
        "selection_method": (
            "Validation top-decile precision, "
            "then average precision, then AUC"
        ),
        "candidates": candidate_results,
        "test_metrics": test_metrics,
        "baseline_test_metrics": baseline_metrics,
        "required_top_decile_precision": required_precision,
        "promotion_criterion_passed": bool(promoted),
        "selected_best_iteration": int(
            winner.best_iteration_ or 800
        ),
        "selected_number_of_trees": int(
            winner.booster_.num_trees()
        ),
        "feature_importance_gain": {
            name: float(value)
            for name, value in zip(
                winner.booster_.feature_name(),
                winner.booster_.feature_importance(
                    importance_type="gain"
                ),
            )
        },
        "feature_columns": FEATURES,
        "note": (
            "Uses transaction-derived features only. "
            "Existing models and registry remain untouched. "
            "Customers may appear in multiple chronological splits."
        ),
    }

    with open(
        METRICS_PATH,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(report, file, indent=4)

    print("\nMODEL SAVED:", MODEL_PATH)
    print("METRICS SAVED:", METRICS_PATH)

    print("\n" + "=" * 65)
    print("TRANSACTION-ONLY EXPERIMENT COMPLETED")
    print("=" * 65)


if __name__ == "__main__":
    main()