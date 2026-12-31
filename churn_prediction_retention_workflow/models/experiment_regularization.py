
import pandas as pd
import lightgbm as lgb

from sklearn.metrics import roc_auc_score, average_precision_score

from models.train import time_split_data
from models.train_lightgbm import (
    TARGET_COLUMN,
    RANDOM_SEED,
)
from models.training_service import DATASET_PATH


FEATURES = [
    "frequency_365d",
    "monetary_365d",
    "days_between_last_two_purchases",
    "categories_bought_365d",
    "avg_basket_365d",
    "app_sessions_30d",
]


data = pd.read_csv(DATASET_PATH)
data["snapshot_date"] = pd.to_datetime(data["snapshot_date"])

train, valid, test = time_split_data(
    data,
    train_end="2025-10-01",
    valid_months=2,
    test_months=2,
)

X_train = train[FEATURES]
y_train = train[TARGET_COLUMN].astype(int)

X_valid = valid[FEATURES]
y_valid = valid[TARGET_COLUMN].astype(int)

negative_count = (y_train == 0).sum()
positive_count = (y_train == 1).sum()
weight_pos = negative_count / positive_count


configurations = {
    "A_current": {
        "num_leaves": 15,
        "min_child_samples": 20,
        "reg_lambda": 0,
    },
    "B_moderate": {
        "num_leaves": 7,
        "min_child_samples": 50,
        "reg_lambda": 1,
    },
    "C_stronger": {
        "num_leaves": 5,
        "min_child_samples": 100,
        "reg_lambda": 5,
    },
}


print("\nREGULARISATION EXPERIMENT")
print("=" * 65)

for name, parameters in configurations.items():

    model = lgb.LGBMClassifier(
        objective="binary",
        n_estimators=100,
        learning_rate=0.05,
        max_depth=-1,
        scale_pos_weight=weight_pos,
        random_state=RANDOM_SEED,
        n_jobs=-1,
        verbosity=-1,
        **parameters,
    )

    model.fit(X_train, y_train)

    train_probabilities = model.predict_proba(X_train)[:, 1]
    valid_probabilities = model.predict_proba(X_valid)[:, 1]

    train_auc = roc_auc_score(
        y_train,
        train_probabilities,
    )

    valid_auc = roc_auc_score(
        y_valid,
        valid_probabilities,
    )

    valid_ap = average_precision_score(
        y_valid,
        valid_probabilities,
    )

    print(f"\nExperiment: {name}")
    print("Parameters:", parameters)
    print("Training AUC:", round(train_auc, 4))
    print("Validation AUC:", round(valid_auc, 4))
    print("Validation average precision:", round(valid_ap, 4))
    print("AUC gap:", round(train_auc - valid_auc, 4))

print("\nRegularisation experiment completed.")
