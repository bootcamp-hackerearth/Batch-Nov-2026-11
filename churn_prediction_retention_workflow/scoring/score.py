
import argparse
import json
from datetime import datetime, timezone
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
HISTORY_DIR = PROJECT_DIR / "scoring" / "history"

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
    "loyalty_points_balance": "Loyalty Points Balance",
}


# =========================================
# 2. LOAD AND VALIDATE MODEL REGISTRY
# =========================================

def load_registry(mode):

    with open(REGISTRY_PATH, "r", encoding="utf-8") as file:
        registry = json.load(file)

    model_version = registry.get("model_version")

    if not model_version:
        raise ValueError("Model version is missing from registry.")

    features = registry.get("features", {})

    registered_features = features.get("feature_columns", [])

    if registered_features != FEATURE_COLUMNS:
        raise ValueError(
            "Model registry features do not match scoring features."
        )

    promoted = features.get("promoted", False)

    if mode == "production" and not promoted:
        raise RuntimeError(
            "Production scoring blocked: model has not passed "
            "the promotion requirements."
        )

    if mode == "experimental" and not promoted:
        print(
            "\nWARNING: Using an unapproved model in EXPERIMENTAL mode."
        )

    return registry, model_version


# =========================================
# 3. LOAD MODEL AND ACTIVE CUSTOMERS
# =========================================

def load_model_and_data(mode):

    print("=" * 65)
    print("WEEKLY CUSTOMER CHURN SCORING")
    print("=" * 65)

    registry, model_version = load_registry(mode)

    model = joblib.load(MODEL_PATH)

    data = pd.read_csv(DATASET_PATH)

    required_columns = [
        "customer_id",
        "snapshot_date",
    ] + FEATURE_COLUMNS

    missing = set(required_columns) - set(data.columns)

    if missing:
        raise ValueError(
            f"Missing dataset columns: {sorted(missing)}"
        )

    data["snapshot_date"] = pd.to_datetime(
        data["snapshot_date"],
        errors="coerce",
    )

    if data["snapshot_date"].isna().any():
        raise ValueError("Dataset contains invalid snapshot dates.")

    latest_date = data["snapshot_date"].max()

    latest_data = data[
        data["snapshot_date"] == latest_date
    ].copy()

    if latest_data["customer_id"].duplicated().any():
        raise ValueError(
            "Duplicate customer records found in latest snapshot."
        )

    # F-05: Active customers must have at least
    # one purchase during the previous 365 days.
    eligible = latest_data[
        latest_data["frequency_365d"] >= 1
    ].copy()

    print("\nSCORING CONFIGURATION")
    print("Mode:", mode.upper())
    print("Model version:", model_version)
    print("Snapshot date:", latest_date.date())
    print("Total snapshot customers:", len(latest_data))
    print("Active customers:", len(eligible))

    if eligible.empty:
        raise ValueError(
            "No active customers found for scoring."
        )

    return model, eligible, latest_date, model_version


# =========================================
# 4. CALCULATE SHAP VALUES
# =========================================

def calculate_shap_values(model, X):

    print("\nCalculating SHAP explanations...")

    explainer = shap.TreeExplainer(model)

    shap_output = explainer.shap_values(X)

    if isinstance(shap_output, shap.Explanation):
        shap_output = shap_output.values

    if isinstance(shap_output, list):
        shap_output = shap_output[1]

    elif (
        isinstance(shap_output, np.ndarray)
        and shap_output.ndim == 3
    ):
        shap_output = shap_output[:, :, 1]

    shap_output = np.asarray(shap_output)

    if shap_output.shape != X.shape:
        raise ValueError(
            f"Unexpected SHAP output shape: {shap_output.shape}"
        )

    return shap_output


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

def generate_scores(
    model,
    customers,
    snapshot_date,
    model_version,
    mode,
):

    print("\nGenerating churn probabilities...")

    X = customers[FEATURE_COLUMNS]

    probabilities = model.predict_proba(X)[:, 1]

    shap_values = calculate_shap_values(model, X)

    results = []

    scored_at = datetime.now(timezone.utc).isoformat()

    for index, (_, customer) in enumerate(
        customers.iterrows()
    ):

        reasons = get_top_reasons(
            shap_values[index]
        )

        results.append({
            "customer_id": str(customer["customer_id"]),
            "score_date": snapshot_date.date().isoformat(),
            "churn_probability": round(
                float(probabilities[index]), 6
            ),
            "reason_1": reasons[0],
            "reason_2": reasons[1],
            "reason_3": reasons[2],
            "model_version": model_version,
            "scoring_mode": mode,
            "scored_at": scored_at,
        })

    return pd.DataFrame(results)


# =========================================
# 7. SAVE LATEST AND HISTORICAL SCORES
# =========================================

def save_scores(results, snapshot_date):

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    HISTORY_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Save the latest scoring output.
    results.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    # Preserve every scoring execution separately.
    run_timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%dT%H%M%S%fZ")

    history_filename = (
        f"weekly_customer_scores_"
        f"{snapshot_date.strftime('%Y-%m-%d')}_"
        f"{run_timestamp}.csv"
    )

    history_path = HISTORY_DIR / history_filename

    results.to_csv(
        history_path,
        index=False,
    )

    print("\nSCORING OUTPUTS SAVED")
    print("Latest scores:", OUTPUT_PATH)
    print("Historical scores:", history_path)


# =========================================
# 8. MAIN
# =========================================

def main():

    parser = argparse.ArgumentParser(
        description="F-05 Weekly Customer Churn Scoring"
    )

    parser.add_argument(
        "--mode",
        choices=["experimental", "production"],
        default="production",
        help="Experimental permits unapproved models; "
             "production requires an approved model.",
    )

    args = parser.parse_args()

    model, customers, snapshot_date, model_version = (
        load_model_and_data(args.mode)
    )

    results = generate_scores(
        model=model,
        customers=customers,
        snapshot_date=snapshot_date,
        model_version=model_version,
        mode=args.mode,
    )

    save_scores(results, snapshot_date)

    print("\nSAMPLE CUSTOMER SCORES")
    print(results.head(5).to_string(index=False))

    print("\nSCORING SUMMARY")
    print("Total customers scored:", len(results))
    print("Model version:", model_version)
    print("Scoring mode:", args.mode)
    print("Average churn probability:",
          round(results["churn_probability"].mean(), 4))

    print("\n" + "=" * 65)
    print("CUSTOMER SCORING COMPLETED SUCCESSFULLY")
    print("=" * 65)


if __name__ == "__main__":
    main()
