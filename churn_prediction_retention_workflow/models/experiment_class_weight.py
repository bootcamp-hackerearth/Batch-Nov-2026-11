
import pandas as pd
import lightgbm as lgb

from sklearn.metrics import roc_auc_score, average_precision_score

from models.train import time_split_data
from models.train_lightgbm import (
    FEATURE_COLUMNS,
    TARGET_COLUMN,
    RANDOM_SEED,
)
from models.training_service import DATASET_PATH


data = pd.read_csv(DATASET_PATH)
data["snapshot_date"] = pd.to_datetime(data["snapshot_date"])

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

negative_count = (y_train == 0).sum()
positive_count = (y_train == 1).sum()
weight_pos = negative_count / positive_count

experiments = {
    "weighted": weight_pos,
    "unweighted": 1.0,
}

print("\nCLASS WEIGHT EXPERIMENT")
print("=" * 60)

for name, weight in experiments.items():

    model = lgb.LGBMClassifier(
        objective="binary",
        n_estimators=100,
        learning_rate=0.05,
        num_leaves=15,
        max_depth=-1,
        scale_pos_weight=weight,
        random_state=RANDOM_SEED,
        n_jobs=-1,
        verbosity=-1,
    )

    model.fit(X_train, y_train)

    probabilities = model.predict_proba(X_valid)[:, 1]

    auc = roc_auc_score(y_valid, probabilities)
    average_precision = average_precision_score(
        y_valid, probabilities
    )

    print(f"\nExperiment: {name}")
    print(f"Class weight: {weight:.4f}")
    print(f"Validation AUC: {auc:.4f}")
    print(f"Average precision: {average_precision:.4f}")
    print(f"Mean predicted probability: {probabilities.mean():.4f}")

print("\nExperiment completed.")
