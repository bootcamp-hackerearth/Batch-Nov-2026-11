
import sys
from dataclasses import dataclass, asdict
from datetime import date
from decimal import Decimal
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap


# =========================================
# 1. PROJECT CONFIGURATION
# =========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATASET_PATH = PROJECT_DIR / "data" / "customer_snapshot_dataset.csv"
MODEL_PATH = PROJECT_DIR / "models" / "lightgbm_churn_model.pkl"
REGISTRY_PATH = PROJECT_DIR / "models" / "model_registry.json"
OUTPUT_PATH = PROJECT_DIR / "scoring" / "weekly_customer_scores.csv"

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
    "loyalty_points_balance"
]

FEATURE_NAMES = {
    "recency_days": "Days Since Last Purchase",
    "frequency_365d": "Purchase Frequency",
    "monetary_365d": "Total Spending",
    "avg_basket_365d": "Average Basket Value",
    "days_between_last_two_purchases": "Days Between Last Purchases",
    "share_discount_orders_90d": "Discount Order Share",
    "categories_bought_365d": "Categories Purchased",
    "email_open_rate_90d": "Email Open Rate",
    "app_sessions_30d": "App Sessions",
    "loyalty_points_balance": "Loyalty Points Balance"
}


# =========================================
# 2. SCORE DATA MODEL
# =========================================

@dataclass
class Score:
    customer_id: str
    score_date: date
    churn_probability: Decimal
    reason_1: str
    reason_2: str
    reason_3: str
    model_version: str


# =========================================
# 3. LOAD MODEL AND DATA
# =========================================

def load_model_and_data():

    print("=" * 60)
    print("WEEKLY CUSTOMER CHURN SCORING")
    print("=" * 60)

    model = joblib.load(MODEL_PATH)

    data = pd.read_csv(DATASET_PATH)

    required_columns = [
        "customer_id",
        "snapshot_date"
    ] + FEATURE_COLUMNS

    missing = set(required_columns) - set(data.columns)

    if missing:
        raise ValueError(f"Missing dataset columns: {missing}")

    data["snapshot_date"] = pd.to_datetime(
        data["snapshot_date"]
    )

    latest_date = data["snapshot_date"].max()

    latest_data = data[
        data["snapshot_date"] == latest_date
    ].copy()

    # Eligible customers must have purchased
    # at least once in the previous 365 days.
    eligible = latest_data[
        latest_data["frequency_365d"] >= 1
    ].copy()

    eligible = eligible.drop_duplicates(
        subset=["customer_id"]
    )

    print("Latest snapshot:", latest_date.date())
    print("Total customers:", len(latest_data))
    print("Eligible customers:", len(eligible))

    if eligible.empty:
        raise ValueError("No eligible customers found.")

    return model, eligible, latest_date


# =========================================
# 4. GENERATE SHAP EXPLANATIONS
# =========================================

def calculate_shap_values(model, X):

    print("\nCalculating SHAP explanations...")

    explainer = shap.TreeExplainer(model)

    shap_values = explainer.shap_values(X)

    if isinstance(shap_values, list):
        shap_values = shap_values[1]

    elif isinstance(shap_values, np.ndarray) and shap_values.ndim == 3:
        shap_values = shap_values[:, :, 1]

    shap_values = np.asarray(shap_values)

    if shap_values.shape != X.shape:
        raise ValueError(
            f"Unexpected SHAP output shape: {shap_values.shape}"
        )

    return shap_values


# =========================================
# 5. GENERATE TOP THREE REASONS
# =========================================

def get_top_reasons(shap_row):

    top_indices = np.argsort(
        np.abs(shap_row)
    )[::-1][:3]

    reasons = []

    for index in top_indices:

        feature = FEATURE_COLUMNS[index]
        impact = float(shap_row[index])

        if impact > 0:
            direction = "Increases churn risk"
        elif impact < 0:
            direction = "Decreases churn risk"
        else:
            direction = "No meaningful impact"

        reasons.append(
            f"{FEATURE_NAMES[feature]}: {direction}"
        )

    return reasons


# =========================================
# 6. GENERATE CUSTOMER SCORES
# =========================================

def generate_scores(model, customers, latest_date):

    print("\nGenerating churn probabilities...")

    X = customers[FEATURE_COLUMNS]

    probabilities = model.predict_proba(X)[:, 1]

    shap_values = calculate_shap_values(model, X)

    # Read model version from registry.
    import json

    with open(REGISTRY_PATH, "r", encoding="utf-8") as file:
        registry = json.load(file)

    model_version = str(
        registry.get("model_version", "unknown")
    )

    score_records = []

    for index, (_, customer) in enumerate(
        customers.iterrows()
    ):

        reasons = get_top_reasons(
            shap_values[index]
        )

        score = Score(
            customer_id=str(customer["customer_id"]),
            score_date=latest_date.date(),
            churn_probability=Decimal(
                str(round(float(probabilities[index]), 6))
            ),
            reason_1=reasons[0],
            reason_2=reasons[1],
            reason_3=reasons[2],
            model_version=model_version
        )

        score_records.append(asdict(score))

    return pd.DataFrame(score_records)


# =========================================
# 7. SAVE WEEKLY SCORES
# =========================================

def save_scores(results):

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    results.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("\nWeekly scores saved successfully!")
    print("Output:", OUTPUT_PATH)


# =========================================
# 8. MAIN
# =========================================

def main():

    model, customers, latest_date = load_model_and_data()

    results = generate_scores(
        model,
        customers,
        latest_date
    )

    save_scores(results)

    print("\nSAMPLE CUSTOMER SCORES")
    print(results.head(5).to_string(index=False))

    print("\nTotal customers scored:", len(results))

    print("\n" + "=" * 60)
    print("WEEKLY SCORING COMPLETED!")
    print("=" * 60)


if __name__ == "__main__":
    main()
