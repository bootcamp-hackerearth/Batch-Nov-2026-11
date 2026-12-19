from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import roc_auc_score


ROOT = Path(__file__).resolve().parent.parent

# Load training snapshots
df = pd.read_csv(ROOT / "data" / "training_snapshots.csv")

# Select test data
dates = pd.to_datetime(df["snapshot_date"])

test = df[
    (dates >= "2026-02-01") &
    (dates <= "2026-03-31")
].copy()

if test.empty:
    raise ValueError("Test dataset is empty")

y_test = test["label_churn"].astype(int).to_numpy()

if len(np.unique(y_test)) < 2:
    raise ValueError("Test data must contain both churn classes")


# Baseline predictions
baseline = (
    (test["recency_days"] > 60) &
    (test["frequency_365d"] <= 2)
).astype(int).to_numpy()


# Load trained LightGBM
saved = joblib.load(ROOT / "data" / "churn_model.joblib")

model = saved["model"]
features = saved["features"]

X_test = test[features].fillna(0)

probabilities = model.predict_proba(X_test)[:, 1]


# Calculate AUC
baseline_auc = roc_auc_score(y_test, baseline)

model_auc = roc_auc_score(y_test, probabilities)


# Top 10% customers
k = max(1, int(np.ceil(len(test) * 0.10)))


# LightGBM precision
model_order = np.argsort(-probabilities, kind="stable")

model_precision = y_test[model_order[:k]].mean()


# Baseline has binary scores (0 or 1).
# Calculate expected precision when tied scores
# are selected without favouring another feature.

high_labels = y_test[baseline == 1]
low_labels = y_test[baseline == 0]

high_count = min(k, len(high_labels))
low_count = k - high_count

high_rate = high_labels.mean() if len(high_labels) else 0
low_rate = low_labels.mean() if len(low_labels) else 0

baseline_precision = (
    high_count * high_rate +
    low_count * low_rate
) / k


# Promotion criteria
required_precision = baseline_precision * 1.10

promoted = model_precision >= required_precision


print("\nMODEL EVALUATION RESULTS")

print("Baseline AUC:", round(baseline_auc, 4))
print("LightGBM AUC:", round(model_auc, 4))

print(
    "Baseline Expected Top-Decile Precision:",
    round(baseline_precision, 4)
)

print(
    "LightGBM Top-Decile Precision:",
    round(model_precision, 4)
)

print(
    "Required Precision:",
    round(required_precision, 4)
)

print("Promotion Gate Passed:", bool(promoted))