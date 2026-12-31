
import pandas as pd
import lightgbm as lgb

from sklearn.metrics import roc_auc_score
from sklearn.inspection import permutation_importance

from models.train import time_split_data
from models.train_lightgbm import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    RANDOM_SEED,
)
from models.training_service import DATASET_PATH


# Load dataset
data = pd.read_csv(DATASET_PATH)
data["snapshot_date"] = pd.to_datetime(data["snapshot_date"])

# Chronological split
train, valid, test = time_split_data(
    data,
    train_end="2025-10-01",
    valid_months=2,
    test_months=2,
)

X_train = train[FEATURE_COLUMNS]
y_train = train[TARGET_COLUMN].astype(int)

X_valid = valid[FEATURE_COLUMNS]
y_valid = valid[TARGET_COLUMN].astype(int)

# Calculate class weight
negative_count = (y_train == 0).sum()
positive_count = (y_train == 1).sum()
weight_pos = negative_count / positive_count

# Train reference model
model = lgb.LGBMClassifier(
    objective="binary",
    n_estimators=100,
    learning_rate=0.05,
    num_leaves=15,
    max_depth=-1,
    scale_pos_weight=weight_pos,
    random_state=RANDOM_SEED,
    n_jobs=-1,
    verbosity=-1,
)

model.fit(X_train, y_train)

# Baseline validation performance
baseline_auc = roc_auc_score(
    y_valid,
    model.predict_proba(X_valid)[:, 1],
)

# Permutation importance on validation data
importance = permutation_importance(
    model,
    X_valid,
    y_valid,
    scoring="roc_auc",
    n_repeats=10,
    random_state=RANDOM_SEED,
    n_jobs=-1,
)

results = pd.DataFrame({
    "feature": FEATURE_COLUMNS,
    "importance_mean": importance.importances_mean,
    "importance_std": importance.importances_std,
})

results = results.sort_values(
    "importance_mean",
    ascending=False,
)

print("\nFEATURE IMPORTANCE DIAGNOSTIC")
print("=" * 65)
print("Baseline validation AUC:", round(baseline_auc, 4))

print("\nPermutation importance:")
print(results.to_string(index=False))

print("\nDiagnostic completed.")
