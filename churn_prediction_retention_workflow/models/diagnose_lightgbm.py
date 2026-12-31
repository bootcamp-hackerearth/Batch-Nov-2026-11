
import pandas as pd
import lightgbm as lgb

from models.train import time_split_data
from models.train_lightgbm import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    RANDOM_SEED,
)

from models.training_service import DATASET_PATH


# 1. Load dataset
data = pd.read_csv(DATASET_PATH)
data["snapshot_date"] = pd.to_datetime(data["snapshot_date"])


# 2. Recreate the existing chronological split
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


# 3. Calculate class weight from training data
negative_count = (y_train == 0).sum()
positive_count = (y_train == 1).sum()

weight_pos = negative_count / positive_count


# 4. Train a diagnostic model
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


# 5. Evaluate training and validation at every iteration
model.fit(
    X_train,
    y_train,
    eval_set=[
        (X_train, y_train),
        (X_valid, y_valid),
    ],
    eval_names=["training", "validation"],
    eval_metric="auc",
)


# 6. Display learning curves
results = model.evals_result_

print("\nTRAINING DIAGNOSTIC")
print("=" * 60)

print("Training records:", len(train))
print("Validation records:", len(valid))
print("Training churn rate:", round(y_train.mean(), 4))
print("Validation churn rate:", round(y_valid.mean(), 4))

print("\nAUC BY ITERATION")
print("-" * 60)

for iteration in range(len(results["training"]["auc"])):
    train_auc = results["training"]["auc"][iteration]
    valid_auc = results["validation"]["auc"][iteration]

    if iteration < 20 or (iteration + 1) % 10 == 0:
        print(
            f"Iteration {iteration + 1:3d} | "
            f"Train AUC: {train_auc:.4f} | "
            f"Validation AUC: {valid_auc:.4f} | "
            f"Gap: {train_auc - valid_auc:.4f}"
        )

best_iteration = (
    results["validation"]["auc"].index(
        max(results["validation"]["auc"])
    ) + 1
)

print("\nBEST VALIDATION ITERATION:", best_iteration)
print(
    "BEST VALIDATION AUC:",
    round(max(results["validation"]["auc"]), 4)
)

print("\nDiagnostic completed.")

