
import math
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score
)

from churn.data.mysql_loader import load_source_data
from churn.data.snapshot_builder import build_snapshot_dataset

from churn.models.train import (
    prepare_datasets,
    time_split,
    calculate_positive_class_weight
)

from churn.models.lightgbm_model import train_lightgbm
from churn.models.baseline import predict_baseline


def build_dataset():
    source_data = load_source_data()
    df = build_snapshot_dataset(data=source_data)
    return df


def evaluate_top_decile(data, score_column, model_name):

    top_decile_count = math.ceil(len(data) * 0.10)

    top_decile = data.sort_values(
        by=[
            score_column,
            "recency_days",
            "frequency_365d",
            "customer_id"
        ],
        ascending=[False, False, True, True]
    ).head(top_decile_count)

    churners = int(top_decile["actual_churn"].sum())

    precision = churners / top_decile_count

    print(f"\n========== {model_name} TOP-DECILE ==========")
    print("Top-decile records:", top_decile_count)
    print("Actual churners:", churners)
    print(f"Top-decile precision: {precision:.4f}")

    return precision, top_decile


def main():

    # Build dataset
    df = build_dataset()

    # Prepare datasets using 6-month training window
    train_end = df["snapshot_date"].max()

    (
        X_train,
        X_valid,
        X_test,
        y_train,
        y_valid,
        y_test
    ) = prepare_datasets(
        df,
        train_end=train_end,
        train_months=6
    )

    # Retrieve test dataframe using the same split
    _, _, test = time_split(
        df,
        train_end=train_end,
        train_months=6,
        valid_months=2,
        test_months=2
    )

    test = test.reset_index(drop=True)

    # Calculate original class weight
    scale_pos_weight = calculate_positive_class_weight(y_train)

    print("\n========== DATASET INFORMATION ==========")
    print("Training records:", len(X_train))
    print("Validation records:", len(X_valid))
    print("Test records:", len(X_test))
    print("Class weight:", scale_pos_weight)

    # Train LightGBM
    model = train_lightgbm(
        X_train,
        y_train,
        X_valid,
        y_valid,
        scale_pos_weight
    )

    # Predict test probabilities
    y_probability = model.predict_proba(
        X_test,
        num_iteration=model.best_iteration_
    )[:, 1]

    y_probability = pd.Series(y_probability).reset_index(drop=True)

    # Standard classification metrics
    y_pred = (y_probability >= 0.5).astype(int)

    test_auc = roc_auc_score(y_test, y_probability)

    pr_auc = average_precision_score(y_test, y_probability)

    accuracy = accuracy_score(y_test, y_pred)

    precision = precision_score(
        y_test,
        y_pred,
        zero_division=0
    )

    recall = recall_score(
        y_test,
        y_pred,
        zero_division=0
    )

    f1 = f1_score(
        y_test,
        y_pred,
        zero_division=0
    )

    print("\n========== LIGHTGBM RESULTS ==========")
    print("Best iteration:", model.best_iteration_)
    print(f"Test AUC:       {test_auc:.4f}")
    print(f"PR-AUC:         {pr_auc:.4f}")
    print(f"Accuracy:       {accuracy:.4f}")
    print(f"Precision:      {precision:.4f}")
    print(f"Recall:         {recall:.4f}")
    print(f"F1-score:       {f1:.4f}")

    # Build comparison dataframe
    comparison = test[
        [
            "customer_id",
            "recency_days",
            "frequency_365d",
            "label_churn"
        ]
    ].copy().reset_index(drop=True)

    comparison = comparison.rename(
        columns={"label_churn": "actual_churn"}
    )

    comparison["actual_churn"] = (
        comparison["actual_churn"].astype(int)
    )

    comparison["lightgbm_probability"] = y_probability

    comparison["baseline_prediction"] = comparison.apply(
        lambda row: predict_baseline(
            row["recency_days"],
            row["frequency_365d"]
        ),
        axis=1
    ).astype(int)

    # Top-decile evaluation
    print("\n========== TOP-DECILE EVALUATION ==========")

    lightgbm_precision, lightgbm_top_decile = evaluate_top_decile(
        comparison,
        "lightgbm_probability",
        "LIGHTGBM"
    )

    baseline_precision, baseline_top_decile = evaluate_top_decile(
        comparison,
        "baseline_prediction",
        "BASELINE"
    )

    # Promotion check
    required_precision = baseline_precision * 1.10

    print("\n========== PROMOTION CHECK ==========")
    print(f"Baseline precision:  {baseline_precision:.4f}")
    print(f"Required precision:  {required_precision:.4f}")
    print(f"LightGBM precision:  {lightgbm_precision:.4f}")

    if lightgbm_precision >= required_precision:
        print("RESULT: Promotion requirement MET")
    else:
        print("RESULT: Promotion requirement NOT MET")

    # Feature importance
    feature_importance = pd.DataFrame({
        "feature": X_train.columns,
        "importance": model.feature_importances_
    })

    feature_importance = feature_importance.sort_values(
        by="importance",
        ascending=False
    )

    print("\n========== FEATURE IMPORTANCE ==========")
    print(feature_importance.to_string(index=False))

    # Top 20 comparison
    print("\n========== MODEL COMPARISON: TOP 20 ==========")

    print("\n--- LIGHTGBM TOP 20 ---")
    print(
        lightgbm_top_decile.head(20).to_string(index=False)
    )

    print("\n--- BASELINE TOP 20 ---")
    print(
        baseline_top_decile.head(20).to_string(index=False)
    )

    print("\n========== EVALUATION COMPLETE ==========")


if __name__ == "__main__":
    main()
