
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import shap

# =========================================
# 1. PROJECT CONFIGURATION
# =========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

DATASET_PATH = PROJECT_DIR / "data" / "customer_snapshot_dataset.csv"
MODEL_PATH = PROJECT_DIR / "models" / "lightgbm_churn_model.pkl"
OUTPUT_PATH = PROJECT_DIR / "reporting" / "shap_explanations.csv"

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

SAMPLE_SIZE = 1000
RANDOM_SEED = 42


# =========================================
# 2. LOAD MODEL AND DATA
# =========================================

def load_model_and_data():

    print("=" * 60)
    print("SHAP CHURN EXPLAINABILITY")
    print("=" * 60)

    print("\n1. Loading trained model...")

    model = joblib.load(MODEL_PATH)

    print("Model loaded successfully!")

    print("\n2. Loading customer dataset...")

    data = pd.read_csv(DATASET_PATH)

    required_columns = (
        FEATURE_COLUMNS +
        ["customer_id", "snapshot_date"]
    )

    missing_columns = (
        set(required_columns) - set(data.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    data["snapshot_date"] = pd.to_datetime(
        data["snapshot_date"]
    )

    # Use the latest snapshot to avoid explaining
    # multiple historical records for each customer.
    latest_date = data["snapshot_date"].max()

    latest_data = data[
        data["snapshot_date"] == latest_date
    ].copy()

    latest_data = latest_data.drop_duplicates(
        subset=["customer_id"]
    )

    print("Latest snapshot:", latest_date.date())
    print("Latest snapshot customers:", len(latest_data))

    return model, latest_data


# =========================================
# 3. CALCULATE SHAP VALUES
# =========================================

def calculate_shap_values(model, data):

    print("\n3. Calculating SHAP values...")

    sample = data.sample(
        n=min(SAMPLE_SIZE, len(data)),
        random_state=RANDOM_SEED
    ).copy()

    X = sample[FEATURE_COLUMNS]

    explainer = shap.TreeExplainer(model)

    shap_values = explainer.shap_values(X)

    # Handle binary-classification SHAP outputs.
    if isinstance(shap_values, list):
        shap_values = shap_values[1]

    elif isinstance(shap_values, np.ndarray) and shap_values.ndim == 3:
        shap_values = shap_values[:, :, 1]

    shap_values = np.asarray(shap_values)

    if shap_values.shape != X.shape:
        raise ValueError(
            f"Unexpected SHAP shape: {shap_values.shape}"
        )

    return sample, X, shap_values


# =========================================
# 4. IDENTIFY TOP THREE REASONS
# =========================================

def generate_customer_explanations(
    model,
    sample,
    X,
    shap_values
):

    print("\n4. Generating top three churn reasons...")

    probabilities = model.predict_proba(X)[:, 1]

    results = pd.DataFrame({
        "customer_id": sample["customer_id"].values,
        "snapshot_date": sample["snapshot_date"].dt.strftime(
            "%Y-%m-%d"
        ).values,
        "churn_probability": probabilities
    })

    feature_names = {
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

    for rank in range(1, 4):

        results[f"reason_{rank}"] = ""
        results[f"reason_{rank}_impact"] = 0.0

    for row_index in range(len(sample)):

        row_shap = shap_values[row_index]

        # Rank by absolute SHAP impact.
        top_indices = np.argsort(
            np.abs(row_shap)
        )[::-1][:3]

        for rank, feature_index in enumerate(
            top_indices,
            start=1
        ):

            feature = FEATURE_COLUMNS[feature_index]

            impact = float(row_shap[feature_index])

            feature_name = feature_names[feature]

            if impact > 0:
                direction = "Increases churn risk"
            elif impact < 0:
                direction = "Decreases churn risk"
            else:
                direction = "No meaningful impact"

            results.at[
                row_index,
                f"reason_{rank}"
            ] = f"{feature_name}: {direction}"

            results.at[
                row_index,
                f"reason_{rank}_impact"
            ] = round(impact, 6)

    results["predicted_churn"] = (
        results["churn_probability"] >= 0.60
    )

    return results


# =========================================
# 5. SAVE EXPLANATION REPORT
# =========================================

def save_explanations(results):

    print("\n5. Saving SHAP explanation report...")

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    results.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("Report saved:", OUTPUT_PATH)


# =========================================
# 6. MAIN
# =========================================

def main():

    model, data = load_model_and_data()

    sample, X, shap_values = calculate_shap_values(
        model,
        data
    )

    results = generate_customer_explanations(
        model,
        sample,
        X,
        shap_values
    )

    save_explanations(results)

    print("\nSample explanations:")

    print(
        results.head(5).to_string(index=False)
    )

    print("\n" + "=" * 60)
    print("SHAP EXPLAINABILITY COMPLETED!")
    print("=" * 60)


if __name__ == "__main__":
    main()
