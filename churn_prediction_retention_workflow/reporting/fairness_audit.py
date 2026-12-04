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
    """Load and merge customer, score and latest snapshot label data."""

    customers = pd.read_csv(DATA_DIR / "customers.csv")
    scores = pd.read_csv(SCORING_DIR / "weekly_customer_scores.csv")
    snapshots = pd.read_csv(DATA_DIR / "customer_snapshot_dataset.csv")

    required_customer = {
        "customer_id", "age", "gender", "city", "customer_value_band"
    }
    required_scores = {
        "customer_id", "score_date", "churn_probability"
    }
    required_snapshots = {
        "customer_id", "snapshot_date", "label_churn"
    }

    if not required_customer.issubset(customers.columns):
        raise ValueError("Customer data is missing required columns.")

    if not required_scores.issubset(scores.columns):
        raise ValueError("Score data is missing required columns.")

    if not required_snapshots.issubset(snapshots.columns):
        raise ValueError("Snapshot data is missing required columns.")

    if customers["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer IDs in customer data.")

    if scores["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer IDs in scoring data.")

    scores["score_date"] = pd.to_datetime(
        scores["score_date"], errors="coerce"
    )
    snapshots["snapshot_date"] = pd.to_datetime(
        snapshots["snapshot_date"], errors="coerce"
    )

    if scores["score_date"].isna().any():
        raise ValueError("Invalid score dates found.")

    if snapshots["snapshot_date"].isna().any():
        raise ValueError("Invalid snapshot dates found.")

    latest_score_date = scores["score_date"].max()
    latest_snapshot = snapshots[
        snapshots["snapshot_date"] == latest_score_date
    ].copy()

    if latest_snapshot.empty:
        raise ValueError(
            "No snapshot labels match the latest scoring date."
        )

    if latest_snapshot["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer IDs in latest snapshot.")

    scores["churn_probability"] = pd.to_numeric(
        scores["churn_probability"], errors="coerce"
    )

    if (
        scores["churn_probability"].isna().any()
        or not scores["churn_probability"].between(0, 1).all()
    ):
        raise ValueError("Invalid churn probabilities found.")

    data = (
        scores.merge(
            customers,
            on="customer_id",
            how="inner",
            validate="one_to_one",
        )
        .merge(
            latest_snapshot[["customer_id", "label_churn"]],
            on="customer_id",
            how="inner",
            validate="one_to_one",
        )
    )

    if data.empty:
        raise ValueError("No matching records available for fairness audit.")

    data["label_churn"] = data["label_churn"].astype(bool)

    data["age"] = pd.to_numeric(data["age"], errors="coerce")

    if data["age"].isna().any():
        raise ValueError("Missing or invalid customer ages found.")

    data["age_group"] = pd.cut(
        data["age"],
        bins=[17, 29, 44, 59, 70],
        labels=["18-29", "30-44", "45-59", "60-70"],
        include_lowest=True,
    )

    return data


def calculate_group_metrics(group_data):
    """Calculate risk and model performance metrics for one group."""

    y_true = group_data["label_churn"].astype(int)
    y_score = group_data["churn_probability"]

    group_size = len(group_data)
    positives = int(y_true.sum())

    top_count = max(1, math.ceil(group_size * TOP_DECILE))
    top_indices = y_score.nlargest(top_count).index
    top_decile_precision = float(y_true.loc[top_indices].mean())

    if y_true.nunique() == 2:
        auc = float(roc_auc_score(y_true, y_score))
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
        raise ValueError("Fairness audit data is missing required columns.")

    results = []

    for group_column in GROUP_COLUMNS:
        grouped = data.groupby(
            group_column, observed=True, dropna=False
        )

        for group_value, group_data in grouped:
            metrics = calculate_group_metrics(group_data)

            results.append({
                "group_attribute": group_column,
                "group_value": str(group_value),
                **metrics,
            })

    return pd.DataFrame(results)


def main():
    """Run and save the fairness audit."""

    REPORTING_DIR.mkdir(parents=True, exist_ok=True)

    data = load_audit_data()
    report = run_fairness_audit(data)

    output_path = REPORTING_DIR / "fairness_audit.csv"
    report.to_csv(output_path, index=False)

    summary = {
        "score_date": str(data["score_date"].max().date()),
        "customers_audited": int(len(data)),
        "score_threshold": SCORE_THRESHOLD,
        "model_version": str(data["model_version"].iloc[0]),
        "scoring_mode": str(data["scoring_mode"].iloc[0]),
        "fairness_audit_file": str(output_path),
        "interpretation": (
            "Descriptive group-level audit. Metrics identify differences "
            "but do not independently establish fairness or unfairness."
        ),
    }

    summary_path = REPORTING_DIR / "fairness_audit_summary.json"

    with open(summary_path, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print("\nFAIRNESS AUDIT COMPLETED")
    print("Customers audited:", len(data))
    print("Score date:", summary["score_date"])
    print("\nGROUP METRICS")
    print(report.to_string(index=False))
    print("\nSaved:", output_path)
    print("Saved:", summary_path)


if __name__ == "__main__":
    main()
