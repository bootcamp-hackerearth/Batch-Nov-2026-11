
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

y_train = train[TARGET_COLUMN].astype(int)
y_valid = valid[TARGET_COLUMN].astype(int)

feature_sets = {
    "all_9_features": FEATURE_COLUMNS,

    "selected_6_features": [
        "frequency_365d",
        "monetary_365d",
        "days_between_last_two_purchases",
        "categories_bought_365d",
        "avg_basket_365d",
        "app_sessions_30d",
    ],
}

negative_count = (y_train == 0).sum()
positive_count = (y_train == 1).sum()
weight_pos = negative_count / positive_count

print("\nFEATURE SELECTION EXPERIMENT")
print("=" * 65)

for experiment_name, features in feature_sets.items():

    X_train = train[features]
    X_valid = valid[features]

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

    probabilities = model.predict_proba(X_valid)[:, 1]

    auc = roc_auc_score(y_valid, probabilities)

    average_precision = average_precision_score(
        y_valid,
        probabilities,
    )

    print(f"\nExperiment: {experiment_name}")
    print("Features:", len(features))
    print("Validation AUC:", round(auc, 4))
    print(
        "Average precision:",
        round(average_precision, 4),
    )
    print(
        "Mean predicted probability:",
        round(probabilities.mean(), 4),
    )

print("\nFeature selection experiment completed.")
