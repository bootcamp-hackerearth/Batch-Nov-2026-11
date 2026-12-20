from pathlib import Path
from datetime import datetime
import joblib
import pandas as pd
import lightgbm as lgb
from lightgbm import LGBMClassifier
from sklearn.metrics import accuracy_score, roc_auc_score
from .models import PROMOTION_LIFT

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_ROOT / "data" / "snapshot_features.csv"
MODEL_DIR = PROJECT_ROOT / "saved_models"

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
    "loyalty_points_balance",
]
# helper fncn 1
def _select_baseline_top_decile(test):
    baseline_predictions = (
        (test["recency_days"] > 60)
        & (test["frequency_365d"] <= 2)
    )

    if baseline_predictions.sum() == 0:
        return test.iloc[0:0]

    top_count = max(1, int(len(test) * 0.10))
    ranked = test.assign(_baseline_score=baseline_predictions.astype(int))
    ranked = ranked.sort_values(
        ["_baseline_score", "customer_id", "snapshot_date"],
        ascending=[False, True, True],
        kind="mergesort"
    )
    return ranked.iloc[:top_count].drop(columns="_baseline_score")


def calculate_baseline_precision(test):
    selected = _select_baseline_top_decile(test)
    if selected.empty:
        return 0.0

    return float(selected["label_churn"].mean())


def check_promotion_gate(precision_top_decile, baseline_precision):
    return evaluate_promotion_gate(
        precision_top_decile,
        baseline_precision
    )["promoted"]


def evaluate_promotion_gate(model_precision, baseline_precision):
    if baseline_precision <= 0:
        raise ValueError("baseline_precision must be greater than 0")

    return {
        "promoted": model_precision >= PROMOTION_LIFT * baseline_precision,
        "lift_ratio": round(model_precision / baseline_precision, 3),
        "model_precision": model_precision,
        "baseline_precision": baseline_precision
    }


def _select_model_top_decile(test, probabilities):
    top_count = max(1, int(len(test) * 0.10))
    ranked = test[["customer_id", "snapshot_date"]].copy()
    ranked["_probability"] = probabilities
    ranked["_position"] = range(len(test))
    ranked = ranked.sort_values(
        ["_probability", "customer_id", "snapshot_date"],
        ascending=[False, True, True],
        kind="mergesort"
    )
    return ranked.iloc[:top_count]["_position"].tolist()


def calculate_model_precision(test, probabilities):
    selected_positions = _select_model_top_decile(test, probabilities)
    return float(test["label_churn"].iloc[selected_positions].mean())



def train_model(
    train_end,
    valid_months=2,
    test_months=2,
    data_file=DATA_FILE,
    model_directory=MODEL_DIR
):
    data = pd.read_csv(data_file)
    data["snapshot_date"] = pd.to_datetime(data["snapshot_date"])

    train_end = pd.Timestamp(train_end)

    # training data end date
    train_cutoff = train_end - pd.DateOffset(
        months=valid_months + test_months
    )
    # validation data end date 
    valid_cutoff = train_end - pd.DateOffset(months=test_months)



    train = data[data["snapshot_date"] <= train_cutoff]
    valid = data[
        (data["snapshot_date"] > train_cutoff)
        & (data["snapshot_date"] <= valid_cutoff)
    ]
    test = data[
        (data["snapshot_date"] > valid_cutoff)
        & (data["snapshot_date"] <= train_end)
    ]

    if train.empty or valid.empty or test.empty:
        raise ValueError("Training, validation or test data is empty")

    X_train = train[FEATURE_COLUMNS]
    y_train = train["label_churn"]

    X_valid = valid[FEATURE_COLUMNS]
    y_valid = valid["label_churn"]

    X_test = test[FEATURE_COLUMNS]
    y_test = test["label_churn"]

    positive = int(y_train.sum())
    negative = len(y_train) - positive

    if positive == 0:
        raise ValueError("No positive churn records in training data")

    model = LGBMClassifier(
        objective="binary",
        n_estimators=1000,
        learning_rate=0.05,
        scale_pos_weight=negative / positive,
        random_state=42,
        verbosity=-1
    )

    model.fit(
        X_train,
        y_train,
        eval_set=[(X_valid, y_valid)],
        eval_metric="auc",
        callbacks=[lgb.early_stopping(50)]
    )

    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = model.predict(X_test)

    auc_test = roc_auc_score(y_test, probabilities)
    accuracy_test = float(accuracy_score(y_test, predictions))

    precision_top_decile = calculate_model_precision(test, probabilities)

    baseline_precision = calculate_baseline_precision(test)

    promoted = check_promotion_gate(
        precision_top_decile,
        baseline_precision
    )

    model_version = datetime.now().strftime("churn_%Y%m%d_%H%M%S")

    model_directory = Path(model_directory)
    model_directory.mkdir(parents=True, exist_ok=True)
    model_path = model_directory / f"{model_version}.joblib"

    joblib.dump(model, model_path)

    print("Training completed!")
    print("Test AUC:", round(auc_test, 4))
    print("Test accuracy:", round(accuracy_test, 4))
    print("Model top-decile precision:", round(precision_top_decile, 4))
    print("Baseline precision:", round(baseline_precision, 4))
    print("Promotion decision:", "PROMOTED" if promoted else "NOT PROMOTED")

    return {
        "model": model,
        "model_version": model_version,
        "auc_test": auc_test,
        "accuracy_test": accuracy_test,
        "precision_top_decile": precision_top_decile,
        "baseline_precision_top_decile": baseline_precision,
        "promoted": promoted,
        "features": FEATURE_COLUMNS,
        "file_path": str(model_path)
    }