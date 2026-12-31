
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

all_features = FEATURE_COLUMNS

selected_features = [
    "frequency_365d",
    "monetary_365d",
    "days_between_last_two_purchases",
    "categories_bought_365d",
    "avg_basket_365d",
    "app_sessions_30d",
]

y_train = train[TARGET_COLUMN].astype(int)

negative_count = (y_train == 0).sum()
positive_count = (y_train == 1).sum()
weight_pos = negative_count / positive_count

feature_sets = {
    "all_9_features": all_features,
    "selected_6_features": selected_features,
}

models = {}

for name, features in feature_sets.items():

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

    model.fit(
        train[features],
        y_train,
    )

    models[name] = (model, features)


print("\nMONTHLY FEATURE COMPARISON")
print("=" * 75)

for month in sorted(valid["snapshot_date"].unique()):

    month_data = valid[
        valid["snapshot_date"] == month
    ]

    y_month = month_data[TARGET_COLUMN].astype(int)

    print(f"\nMonth: {month:%B %Y}")
    print("Records:", len(month_data))
    print("Actual churn rate:", round(y_month.mean(), 4))

    for name, (model, features) in models.items():

        probabilities = model.predict_proba(
            month_data[features]
        )[:, 1]

        auc = roc_auc_score(y_month, probabilities)

        ap = average_precision_score(
            y_month,
            probabilities,
        )

        print(f"\n{name}")
        print("AUC:", round(auc, 4))
        print("Average precision:", round(ap, 4))

print("\nMonthly comparison completed.")
