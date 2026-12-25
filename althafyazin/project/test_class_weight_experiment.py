
import math

import pandas as pd

from sklearn.metrics import (
    roc_auc_score,
    average_precision_score,
    brier_score_loss,
    log_loss
)

from churn.config import SCORE_THRESHOLD

from churn.data.mysql_loader import load_source_data
from churn.data.snapshot_builder import build_snapshot_dataset

from churn.models.train import (
    prepare_datasets,
    time_split,
    calculate_positive_class_weight
)

from churn.models.lightgbm_model import train_lightgbm


def evaluate_top_decile(data, probabilities):

    comparison = data.copy()

    comparison["predicted_probability"] = probabilities

    top_count = math.ceil(len(comparison) * 0.10)

    top_decile = comparison.sort_values(
        by=[
            "predicted_probability",
            "recency_days",
            "frequency_365d",
            "customer_id"
        ],
        ascending=[False, False, True, True]
    ).head(top_count)

    actual_churners = int(
        top_decile["label_churn"].sum()
    )

    return actual_churners / top_count


def evaluate_model(
    model_name,
    scale_pos_weight,
    X_train,
    y_train,
    X_valid,
    y_valid,
    X_test,
    y_test,
    test
):

    print("\n" + "=" * 65)
    print(f"TRAINING: {model_name}")
    print(f"scale_pos_weight: {scale_pos_weight:.4f}")
    print("=" * 65)

    model = train_lightgbm(
        X_train,
        y_train,
        X_valid,
        y_valid,
        scale_pos_weight
    )

    probabilities = model.predict_proba(
        X_test,
        num_iteration=model.best_iteration_
    )[:, 1]

    roc_auc = roc_auc_score(
        y_test,
        probabilities
    )

    pr_auc = average_precision_score(
        y_test,
        probabilities
    )

    brier = brier_score_loss(
        y_test,
        probabilities
    )

    cross_entropy = log_loss(
        y_test,
        probabilities
    )

    top_decile_precision = evaluate_top_decile(
        test,
        probabilities
    )

    eligible_count = int(
        (probabilities >= SCORE_THRESHOLD).sum()
    )

    total_customers = len(probabilities)

    eligible_percentage = (
        eligible_count / total_customers
    ) * 100

    print("\n--- Evaluation Metrics ---")
    print(f"Best iteration:          {model.best_iteration_}")
    print(f"ROC-AUC:                 {roc_auc:.4f}")
    print(f"PR-AUC:                  {pr_auc:.4f}")
    print(f"Top-decile precision:    {top_decile_precision:.4f}")
    print(f"Brier score:             {brier:.4f}")
    print(f"Log loss:                {cross_entropy:.4f}")

    print("\n--- Probability Distribution ---")
    print(f"Minimum:                 {probabilities.min():.4f}")
    print(f"Median:                  {pd.Series(probabilities).median():.4f}")
    print(f"90th percentile:         {pd.Series(probabilities).quantile(0.90):.4f}")
    print(f"95th percentile:         {pd.Series(probabilities).quantile(0.95):.4f}")
    print(f"Maximum:                 {probabilities.max():.4f}")

    print("\n--- Campaign Eligibility ---")
    print(f"Threshold:               {SCORE_THRESHOLD:.2f}")
    print(f"Eligible customers:      {eligible_count}")
    print(f"Total test customers:    {total_customers}")
    print(f"Eligible percentage:     {eligible_percentage:.2f}%")

    return {
        "experiment": model_name,
        "scale_pos_weight": scale_pos_weight,
        "best_iteration": model.best_iteration_,
        "roc_auc": roc_auc,
        "pr_auc": pr_auc,
        "top_decile_precision": top_decile_precision,
        "brier_score": brier,
        "log_loss": cross_entropy,
        "eligible_customers": eligible_count,
        "eligible_percentage": eligible_percentage
    }


def main():

    # 1. Build the dataset
    print("Loading source data...")

    source_data = load_source_data()

    df = build_snapshot_dataset(
        data=source_data
    )

    train_end = df["snapshot_date"].max()

    # 2. Prepare the same chronological split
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
        train_months=6,
        valid_months=2,
        test_months=2
    )

    # 3. Get the original test records
    _, _, test = time_split(
        df,
        train_end=train_end,
        train_months=6,
        valid_months=2,
        test_months=2
    )

    test = test.reset_index(drop=True)

    # 4. Calculate the existing class weight
    original_weight = calculate_positive_class_weight(
        y_train
    )

    print("\n========== DATASET INFORMATION ==========")

    print("Training records:", len(X_train))
    print("Validation records:", len(X_valid))
    print("Testing records:", len(X_test))

    print("\nTraining class distribution:")
    print(y_train.value_counts().sort_index())

    print("\nOriginal class weight:", original_weight)

    # 5. Define experiments
    experiments = [
        ("Current Weight", original_weight),
        ("1.5x Weight", original_weight * 1.5),
        ("2x Weight", original_weight * 2),
        ("3x Weight", original_weight * 3)
    ]

    results = []

    # 6. Train and evaluate each experiment
    for name, weight in experiments:

        result = evaluate_model(
            name,
            weight,
            X_train,
            y_train,
            X_valid,
            y_valid,
            X_test,
            y_test,
            test
        )

        results.append(result)

    # 7. Display final comparison
    results_df = pd.DataFrame(results)

    print("\n" + "=" * 85)
    print("FINAL CLASS WEIGHT EXPERIMENT COMPARISON")
    print("=" * 85)

    print(
        results_df.to_string(
            index=False,
            float_format=lambda value: f"{value:.4f}"
        )
    )

    # 8. Save experiment results
    results_df.to_csv(
        "class_weight_experiment_results.csv",
        index=False
    )

    print(
        "\nResults saved to "
        "class_weight_experiment_results.csv"
    )


if __name__ == "__main__":
    main()
