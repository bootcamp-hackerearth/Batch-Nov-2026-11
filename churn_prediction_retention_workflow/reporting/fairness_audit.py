from pathlib import Path
import json
import math

import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
)


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
SCORING_DIR = BASE_DIR / "scoring"
HISTORY_DIR = SCORING_DIR / "history"
REPORTING_DIR = BASE_DIR / "reporting"

SCORE_THRESHOLD = 0.60
TOP_DECILE = 0.10

GROUP_COLUMNS = [
    "gender",
    "age_group",
    "city",
    "customer_value_band",
]


def load_audit_data():
    """
    Load customer data, historical scores and matching observed
    churn labels.

    The latest operational scoring snapshot may not have matured
    churn labels. Therefore, fairness evaluation uses the latest
    historical scoring file with a matching labelled snapshot.
    """

    customers = pd.read_csv(
        DATA_DIR / "customers.csv",
        dtype={"customer_id": str},
    )

    snapshots = pd.read_csv(
        DATA_DIR / "customer_snapshot_dataset.csv",
        dtype={"customer_id": str},
    )

    required_customer = {
        "customer_id",
        "age",
        "gender",
        "city",
        "customer_value_band",
    }

    required_snapshots = {
        "customer_id",
        "snapshot_date",
        "label_churn",
    }

    if not required_customer.issubset(customers.columns):
        raise ValueError(
            "Customer data is missing required columns."
        )

    if not required_snapshots.issubset(snapshots.columns):
        raise ValueError(
            "Snapshot data is missing required columns."
        )

    if customers["customer_id"].duplicated().any():
        raise ValueError(
            "Duplicate customer IDs in customer data."
        )

    snapshots["snapshot_date"] = pd.to_datetime(
        snapshots["snapshot_date"],
        errors="coerce",
    )

    if snapshots["snapshot_date"].isna().any():
        raise ValueError(
            "Invalid snapshot dates found."
        )

    if snapshots["customer_id"].isna().any():
        raise ValueError(
            "Missing customer IDs in snapshot data."
        )

    if not HISTORY_DIR.exists():
        raise FileNotFoundError(
            f"Historical scoring directory not found: {HISTORY_DIR}"
        )

    history_files = list(
        HISTORY_DIR.glob("weekly_customer_scores_*.csv")
    )

    if not history_files:
        raise FileNotFoundError(
            "No historical scoring files found for fairness evaluation."
        )

    required_scores = {
        "customer_id",
        "score_date",
        "churn_probability",
    }

    valid_candidates = []

    # Identify historical scoring files with genuine matching labels.
    for score_file in history_files:

        candidate = pd.read_csv(
            score_file,
            dtype={"customer_id": str},
        )

        if not required_scores.issubset(candidate.columns):
            continue

        if candidate.empty:
            continue

        if candidate["customer_id"].isna().any():
            continue

        if candidate["customer_id"].duplicated().any():
            continue

        candidate["score_date"] = pd.to_datetime(
            candidate["score_date"],
            errors="coerce",
        )

        if candidate["score_date"].isna().any():
            continue

        if candidate["score_date"].nunique() != 1:
            continue

        score_date = candidate["score_date"].iloc[0]

        matching_snapshot = snapshots[
            snapshots["snapshot_date"] == score_date
        ]

        if matching_snapshot.empty:
            continue

        if matching_snapshot["customer_id"].duplicated().any():
            continue

        score_ids = set(candidate["customer_id"])

        snapshot_ids = set(
            matching_snapshot["customer_id"]
        )

        customer_ids = set(
            customers["customer_id"]
        )

        # Require every scored customer to have customer details
        # and an observed label on the same snapshot date.
        if not score_ids.issubset(customer_ids):
            continue

        if not score_ids.issubset(snapshot_ids):
            continue

        valid_candidates.append(
            (score_date, score_file, candidate)
        )

    if not valid_candidates:
        raise ValueError(
            "No historical scoring file has complete matching "
            "customer records and labelled snapshots."
        )

    # Select the latest date with genuine observed labels.
    latest_score_date = max(
        item[0] for item in valid_candidates
    )

    latest_candidates = [
        item
        for item in valid_candidates
        if item[0] == latest_score_date
    ]

    # If several files exist for the same date, select the newest.
    _, selected_file, scores = max(
        latest_candidates,
        key=lambda item: item[1].stat().st_mtime,
    )

    print("\nSelected historical scoring file:")
    print(selected_file.name)

    print(
        "Fairness evaluation date:",
        latest_score_date.date(),
    )

    latest_snapshot = snapshots[
        snapshots["snapshot_date"] == latest_score_date
    ].copy()

    scores["churn_probability"] = pd.to_numeric(
        scores["churn_probability"],
        errors="coerce",
    )

    if (
        scores["churn_probability"].isna().any()
        or not scores["churn_probability"].between(0, 1).all()
    ):
        raise ValueError(
            "Invalid churn probabilities found."
        )

    data = (
        scores.merge(
            customers,
            on="customer_id",
            how="inner",
            validate="one_to_one",
        )
        .merge(
            latest_snapshot[
                ["customer_id", "label_churn"]
            ],
            on="customer_id",
            how="inner",
            validate="one_to_one",
        )
    )

    if data.empty:
        raise ValueError(
            "No matching records available for fairness audit."
        )

    if len(data) != len(scores):
        raise ValueError(
            "Some scored customers could not be matched "
            "to customer details and observed labels."
        )

    if data["label_churn"].isna().any():
        raise ValueError(
            "Missing churn labels found in fairness audit data."
        )

    data["label_churn"] = data["label_churn"].astype(bool)

    data["age"] = pd.to_numeric(
        data["age"],
        errors="coerce",
    )

    if data["age"].isna().any():
        raise ValueError(
            "Missing or invalid customer ages found."
        )

    data["age_group"] = pd.cut(
        data["age"],
        bins=[17, 29, 44, 59, 70],
        labels=["18-29", "30-44", "45-59", "60-70"],
        include_lowest=True,
    )

    if "model_version" not in data.columns:
        data["model_version"] = "unknown"

    if "scoring_mode" not in data.columns:
        data["scoring_mode"] = "historical"

    return data


def calculate_group_metrics(group_data):
    """Calculate risk and model performance metrics for one group."""

    y_true = group_data["label_churn"].astype(int)
    y_score = group_data["churn_probability"]

    group_size = len(group_data)
    positives = int(y_true.sum())

    top_count = max(
        1,
        math.ceil(group_size * TOP_DECILE),
    )

    top_indices = y_score.nlargest(top_count).index

    top_decile_precision = float(
        y_true.loc[top_indices].mean()
    )

    if y_true.nunique() == 2:

        auc = float(
            roc_auc_score(y_true, y_score)
        )

        average_precision = float(
            average_precision_score(y_true, y_score)
        )

    else:

        auc = None
        average_precision = None

    return {
        "customer_count": group_size,
        "actual_churned": positives,
        "actual_churn_rate": float(y_true.mean()),
        "average_predicted_risk": float(y_score.mean()),
        "selection_rate_at_060": float(
            (y_score >= SCORE_THRESHOLD).mean()
        ),
        "roc_auc": auc,
        "average_precision": average_precision,
        "top_decile_precision": top_decile_precision,
    }


def run_fairness_audit(data):
    """Generate group-level fairness metrics."""

    required = {
        "label_churn",
        "churn_probability",
        *GROUP_COLUMNS,
    }

    if not required.issubset(data.columns):
        raise ValueError(
            "Fairness audit data is missing required columns."
        )

    results = []

    for group_column in GROUP_COLUMNS:

        grouped = data.groupby(
            group_column,
            observed=True,
            dropna=False,
        )

        for group_value, group_data in grouped:

            metrics = calculate_group_metrics(
                group_data
            )

            results.append({
                "group_attribute": group_column,
                "group_value": str(group_value),
                **metrics,
            })

    return pd.DataFrame(results)


def main():
    """Run and save the fairness audit."""

    REPORTING_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    data = load_audit_data()

    report = run_fairness_audit(data)

    output_path = (
        REPORTING_DIR / "fairness_audit.csv"
    )

    report.to_csv(
        output_path,
        index=False,
    )

    summary = {
        "score_date": str(
            data["score_date"].max().date()
        ),
        "customers_audited": int(len(data)),
        "score_threshold": SCORE_THRESHOLD,
        "model_version": str(
            data["model_version"].iloc[0]
        ),
        "scoring_mode": str(
            data["scoring_mode"].iloc[0]
        ),
        "evaluation_type": "Historical labelled evaluation",
        "fairness_audit_file": str(output_path),
        "interpretation": (
            "Descriptive group-level audit using historical "
            "scores matched to observed churn labels. Metrics "
            "identify group differences but do not independently "
            "establish fairness or unfairness. This report does "
            "not evaluate the latest unlabeled operational scoring "
            "snapshot."
        ),
    }

    summary_path = (
        REPORTING_DIR / "fairness_audit_summary.json"
    )

    with open(
        summary_path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            summary,
            file,
            indent=4,
        )

    print("\nFAIRNESS AUDIT COMPLETED")

    print(
        "Customers audited:",
        len(data),
    )

    print(
        "Score date:",
        summary["score_date"],
    )

    print(
        "Model version:",
        summary["model_version"],
    )

    print(
        "Scoring mode:",
        summary["scoring_mode"],
    )

    print("\nGROUP METRICS")

    print(
        report.to_string(index=False)
    )

    print("\nSaved:", output_path)

    print("Saved:", summary_path)


if __name__ == "__main__":
    main()