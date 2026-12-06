
from pathlib import Path
import joblib
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    roc_auc_score,
    average_precision_score,
    brier_score_loss,
    log_loss,
)

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from models.train import time_split_data


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = PROJECT_DIR / "data" / "customer_snapshot_dataset.csv"
MODEL_PATH = PROJECT_DIR / "models" / "lightgbm_transaction_only.pkl"
CALIBRATOR_PATH = PROJECT_DIR / "models" / "churn_probability_calibrator.pkl"


# --------------------------------------------------
# 2. LOAD DATA AND MODEL
# --------------------------------------------------

df = pd.read_csv(DATA_PATH)

model = joblib.load(MODEL_PATH)

train_df, valid_df, test_df = time_split_data(
    df,
    train_end="2025-10-01",
    valid_months=2,
    test_months=2,
)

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

X_valid = valid_df[FEATURES]
y_valid = valid_df[TARGET].astype(int)

X_test = test_df[FEATURES]
y_test = test_df[TARGET].astype(int)


# --------------------------------------------------
# 3. GET RAW MODEL PROBABILITIES
# --------------------------------------------------

valid_scores = model.predict_proba(X_valid)[:, 1]
test_scores = model.predict_proba(X_test)[:, 1]


# --------------------------------------------------
# 4. TRAIN PROBABILITY CALIBRATOR
# --------------------------------------------------

calibrator = LogisticRegression(
    solver="lbfgs",
    max_iter=1000,
)

calibrator.fit(
    valid_scores.reshape(-1, 1),
    y_valid,
)


# --------------------------------------------------
# 5. SAVE CALIBRATOR
# --------------------------------------------------

joblib.dump(calibrator, CALIBRATOR_PATH)

print("\nCalibrator saved successfully:")
print(CALIBRATOR_PATH)


# --------------------------------------------------
# 6. CALIBRATE TEST PROBABILITIES
# --------------------------------------------------

calibrated_scores = calibrator.predict_proba(
    test_scores.reshape(-1, 1)
)[:, 1]


# --------------------------------------------------
# 7. EVALUATE RAW VS CALIBRATED MODEL
# --------------------------------------------------

print("\n========== TEST PERFORMANCE ==========")

print(f"Raw ROC-AUC:        {roc_auc_score(y_test, test_scores):.5f}")
print(f"Calibrated ROC-AUC: {roc_auc_score(y_test, calibrated_scores):.5f}")

print(f"\nRaw Average Precision:        {average_precision_score(y_test, test_scores):.5f}")
print(f"Calibrated Average Precision: {average_precision_score(y_test, calibrated_scores):.5f}")

print(f"\nRaw Brier Score:        {brier_score_loss(y_test, test_scores):.5f}")
print(f"Calibrated Brier Score: {brier_score_loss(y_test, calibrated_scores):.5f}")

print(f"\nRaw Log Loss:        {log_loss(y_test, test_scores):.5f}")
print(f"Calibrated Log Loss: {log_loss(y_test, calibrated_scores):.5f}")

print(f"\nActual churn rate:       {y_test.mean():.2%}")
print(f"Raw average probability: {test_scores.mean():.2%}")
print(f"Calibrated average:      {calibrated_scores.mean():.2%}")


# --------------------------------------------------
# 8. CALIBRATION TABLE
# --------------------------------------------------

results = pd.DataFrame({
    "actual": y_test.to_numpy(),
    "predicted_probability": calibrated_scores,
})

results["probability_group"] = pd.qcut(
    results["predicted_probability"],
    q=10,
    labels=False,
    duplicates="drop",
)

calibration_table = (
    results.groupby("probability_group")
    .agg(
        customers=("actual", "count"),
        average_predicted_probability=("predicted_probability", "mean"),
        actual_churn_rate=("actual", "mean"),
    )
)

print("\n========== CALIBRATION TABLE ==========")
print(calibration_table.to_string())


print("\nCalibration evaluation completed.")

from sklearn.metrics import accuracy_score, confusion_matrix, classification_report

THRESHOLD = 0.50

predicted_classes = (calibrated_scores >= THRESHOLD).astype(int)

print("\n========== CLASSIFICATION RESULTS ==========")
print(f"Accuracy: {accuracy_score(y_test, predicted_classes) * 100:.2f}%")
print(f"Threshold: {THRESHOLD}")

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predicted_classes))

print("\nClassification Report:")
print(classification_report(y_test, predicted_classes))