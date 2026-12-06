
from pathlib import Path
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_DIR / "data" / "customer_snapshot_dataset.csv"
MODEL_PATH = PROJECT_DIR / "models" / "lightgbm_transaction_only.pkl"
CALIBRATOR_PATH = PROJECT_DIR / "models" / "churn_probability_calibrator.pkl"

OUTPUT_PATH = (
    PROJECT_DIR / "scoring" /
    "transaction_only_calibrated_predictions.csv"
)


# --------------------------------------------------
# 2. MODEL FEATURES
# --------------------------------------------------

FEATURES = [
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "days_between_last_two_purchases",
    "share_discount_orders_90d",
    "categories_bought_365d",
]


# --------------------------------------------------
# 3. LOAD MODEL AND CALIBRATOR
# --------------------------------------------------

model = joblib.load(MODEL_PATH)
calibrator = joblib.load(CALIBRATOR_PATH)

print("Model loaded successfully.")
print("Calibrator loaded successfully.")


# --------------------------------------------------
# 4. LOAD LATEST CUSTOMER SNAPSHOT
# --------------------------------------------------

df = pd.read_csv(DATA_PATH)

df["snapshot_date"] = pd.to_datetime(df["snapshot_date"])

latest_date = df["snapshot_date"].max()

latest_df = (
    df[df["snapshot_date"] == latest_date]
    .copy()
    .reset_index(drop=True)
)

print(f"\nLatest snapshot date: {latest_date.date()}")
print(f"Customers to score: {len(latest_df)}")


# --------------------------------------------------
# 5. PREPARE FEATURES
# --------------------------------------------------

X = latest_df[FEATURES].copy()

X = X.replace([float("inf"), float("-inf")], pd.NA)


# --------------------------------------------------
# 6. GENERATE CHURN PROBABILITIES
# --------------------------------------------------

raw_probabilities = model.predict_proba(X)[:, 1]

calibrated_probabilities = calibrator.predict_proba(
    raw_probabilities.reshape(-1, 1)
)[:, 1]


# --------------------------------------------------
# 7. CREATE CUSTOMER PREDICTIONS
# --------------------------------------------------

predictions = pd.DataFrame({
    "customer_id": latest_df["customer_id"].values,
    "snapshot_date": latest_df["snapshot_date"].dt.strftime("%Y-%m-%d"),
    "raw_churn_probability": raw_probabilities,
    "calibrated_churn_probability": calibrated_probabilities,
})

predictions["calibrated_churn_percentage"] = (
    predictions["calibrated_churn_probability"] * 100
).round(2)

predictions = predictions.sort_values(
    by="calibrated_churn_probability",
    ascending=False,
).reset_index(drop=True)

predictions.insert(
    0,
    "churn_risk_rank",
    range(1, len(predictions) + 1),
)


# --------------------------------------------------
# 8. SAVE COMPLETE PREDICTIONS
# --------------------------------------------------

predictions.to_csv(OUTPUT_PATH, index=False)


# --------------------------------------------------
# 9. DISPLAY TOP 20 IN TERMINAL
# --------------------------------------------------

top_20 = predictions[
    [
        "churn_risk_rank",
        "customer_id",
        "calibrated_churn_percentage",
    ]
].head(20)

print("\n" + "=" * 70)
print("          TOP 20 CUSTOMERS WITH HIGHEST CHURN RISK")
print("=" * 70)

print(top_20.to_string(index=False))

print("=" * 70)
print(f"Total customers scored: {len(predictions)}")
print(
    f"Average churn probability: "
    f"{predictions['calibrated_churn_probability'].mean():.2%}"
)
print(
    f"Highest churn probability: "
    f"{predictions['calibrated_churn_probability'].max():.2%}"
)
print("=" * 70)


# --------------------------------------------------
# 10. OUTPUT LOCATION
# --------------------------------------------------

print("\nPrediction CSV saved successfully:")
print(OUTPUT_PATH)

# CLASSIFICATION ACCURACY

THRESHOLD = 0.50

predicted_classes = (calibrated_scores >= THRESHOLD).astype(int)

accuracy = accuracy_score(y_test, predicted_classes)

print("\n========== CLASSIFICATION ACCURACY ==========")
print(f"Classification Accuracy: {accuracy * 100:.2f}%")
print(f"Classification Threshold: {THRESHOLD}")

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predicted_classes))

print("\nClassification Report:")
print(classification_report(y_test, predicted_classes))