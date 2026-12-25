
"""Compare feature and class-weight experiments without changing production training.

Run from the project root:
    python test_probability_experiment.py
"""

import math
from datetime import date

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier, early_stopping
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    roc_auc_score,
)

from churn import create_app
from churn.data.snapshot_db_loader import load_snapshot_data
from churn.models.train import (
    time_split,
    calculate_positive_class_weight,
)


ALL_FEATURES = [
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "days_between_last_two_purchases",
    "share_discount_orders_90d",
    "categories_bought_365d",
    "email_open_rate_90d",
    "app_sessions_30d",
]

REMOVED_FEATURES = {
    "days_between_last_two_purchases",
    "categories_bought_365d",
}

REDUCED_FEATURES = [
    feature for feature in ALL_FEATURES
    if feature not in REMOVED_FEATURES
]


def top_decile_precision(y_true, probabilities):
    count = max(1, math.ceil(len(probabilities) * 0.10))
    top_indices = np.argsort(-probabilities)[:count]

    return float(
        np.asarray(y_true)[top_indices].mean()
    )


def prepare_variant(train, valid, test, features):

    X_train = train[features].apply(
        pd.to_numeric,
        errors="coerce"
    )

    X_valid = valid[features].apply(
        pd.to_numeric,
        errors="coerce"
    )

    X_test = test[features].apply(
        pd.to_numeric,
        errors="coerce"
    )

    # Calculate medians using training data only.
    medians = X_train.median()

    if medians.isna().any():
        bad = medians[medians.isna()].index.tolist()

        raise ValueError(
            f"Cannot impute all-null training features: {bad}"
        )

    return (
        X_train.fillna(medians),
        X_valid.fillna(medians),
        X_test.fillna(medians),
    )


def fit_and_report(
    name,
    features,
    weighting,
    train,
    valid,
    test
):

    X_train, X_valid, X_test = prepare_variant(
        train,
        valid,
        test,
        features
    )

    y_train = train["label_churn"].astype(int)
    y_valid = valid["label_churn"].astype(int)
    y_test = test["label_churn"].astype(int)

    params = {
        "objective": "binary",
        "n_estimators": 1000,
        "learning_rate": 0.05,
        "num_leaves": 31,
        "max_depth": -1,
        "random_state": 42,
        "n_jobs": -1,
        "verbosity": -1,
    }

    if weighting == "balanced":

        params["class_weight"] = "balanced"

    elif weighting == "current_scale_pos_weight":

        params["scale_pos_weight"] = (
            calculate_positive_class_weight(y_train)
        )

    elif weighting != "none":

        raise ValueError(
            f"Unknown weighting: {weighting}"
        )

    model = LGBMClassifier(**params)

    model.fit(
        X_train,
        y_train,
        eval_X=X_valid,
        eval_y=y_valid,
        eval_metric="auc",
        callbacks=[
            early_stopping(
                stopping_rounds=50,
                verbose=False
            )
        ],
    )

    probabilities = model.predict_proba(
        X_test,
        num_iteration=model.best_iteration_
    )[:, 1]

    result = {
        "experiment": name,
        "features": len(features),
        "weighting": weighting,
        "best_iteration": int(
            model.best_iteration_ or 0
        ),
        "roc_auc": roc_auc_score(
            y_test,
            probabilities
        ),
        "pr_auc": average_precision_score(
            y_test,
            probabilities
        ),
        "top_decile_precision": top_decile_precision(
            y_test,
            probabilities
        ),
        "brier_score": brier_score_loss(
            y_test,
            probabilities
        ),
        "actual_churn_rate": float(y_test.mean()),
        "prob_min": float(probabilities.min()),
        "prob_median": float(np.median(probabilities)),
        "prob_mean": float(probabilities.mean()),
        "prob_p90": float(np.percentile(probabilities, 90)),
        "prob_p95": float(np.percentile(probabilities, 95)),
        "prob_p99": float(np.percentile(probabilities, 99)),
        "prob_max": float(probabilities.max()),
    }

    print("\n" + "=" * 72)
    print(name)

    for key, value in result.items():

        if key != "experiment":
            print(f"{key}: {value}")

    return result


def main():

    print("=" * 60)
    print("RET-CP-05 PROBABILITY EXPERIMENT")
    print("=" * 60)

    raw_end = input(
        "\nTraining end date (YYYY-MM-DD, same date as your current run): "
    ).strip()

    try:
        train_end = date.fromisoformat(raw_end)

    except ValueError as exc:

        raise SystemExit(
            "Enter the date as YYYY-MM-DD."
        ) from exc

    app = create_app()

    with app.app_context():

        df = load_snapshot_data(train_end)

    train, valid, test = time_split(
        df,
        train_end=train_end,
        train_months=6,
        valid_months=2,
        test_months=2,
    )

    for label, section in [
        ("train", train),
        ("validation", valid),
        ("test", test)
    ]:

        if (
            section.empty
            or section["label_churn"].nunique() < 2
        ):

            raise SystemExit(
                f"{label} split is empty or has only one target class."
            )

        print(
            f"{label}: {len(section)} rows; "
            f"churn rate={section['label_churn'].mean():.4f}"
        )

    experiments = [
        (
            "current_9_features_current_weight",
            ALL_FEATURES,
            "current_scale_pos_weight"
        ),
        (
            "7_features_current_weight",
            REDUCED_FEATURES,
            "current_scale_pos_weight"
        ),
        (
            "7_features_balanced_weight",
            REDUCED_FEATURES,
            "balanced"
        ),
        (
            "9_features_balanced_weight",
            ALL_FEATURES,
            "balanced"
        ),
    ]

    results = [
        fit_and_report(
            name,
            features,
            weighting,
            train,
            valid,
            test
        )
        for name, features, weighting in experiments
    ]

    output = pd.DataFrame(results).sort_values(
        ["top_decile_precision", "roc_auc"],
        ascending=False
    )

    output_path = "probability_experiment_results.csv"

    output.to_csv(
        output_path,
        index=False
    )

    print("\nCOMPARISON")
    print(
        output.to_string(index=False)
    )

    print(f"\nSaved results to {output_path}")

    print(
        "\nNo production model, model registry, "
        "or scoring API was changed."
    )


if __name__ == "__main__":
    main()
