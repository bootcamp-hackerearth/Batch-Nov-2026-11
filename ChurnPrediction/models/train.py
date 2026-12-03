import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score
import math
from models.baseline import predict_baseline


def time_split_training(
    data: pd.DataFrame,
    train_end: str,
    valid_months: int = 2,
    test_months: int = 2
):
    train_end = pd.Timestamp(train_end)

    train_cutoff = train_end - pd.DateOffset(
        months=valid_months + test_months
    )

    valid_cutoff = train_end - pd.DateOffset(
        months=test_months
    )

    train_data = data[
        data["snapshot_date"] <= train_cutoff
    ].copy()

    valid_data = data[
        (data["snapshot_date"] > train_cutoff) &
        (data["snapshot_date"] <= valid_cutoff)
    ].copy()

    test_data = data[
        (data["snapshot_date"] > valid_cutoff) &
        (data["snapshot_date"] <= train_end)
    ].copy()

    return train_data, valid_data, test_data


def calculate_class_weight(y):
    negative_count = (y == 0).sum()
    positive_count = (y == 1).sum()

    if positive_count == 0:
        raise ValueError("No positive samples found")

    return negative_count / positive_count



def train_lightgbm(X_train, y_train, X_valid, y_valid, weight_pos):

    model = lgb.LGBMClassifier(
        scale_pos_weight=weight_pos,
        n_estimators=500,
        learning_rate=0.05,
        random_state=42
    )

    model.fit(
        X_train,
        y_train,
        eval_set=[(X_valid, y_valid)],
        eval_metric="auc",
        callbacks=[
            lgb.early_stopping(stopping_rounds=20)
        ]
    )

    valid_predictions = model.predict_proba(X_valid)[:, 1]
    valid_auc = roc_auc_score(y_valid, valid_predictions)

    return model, valid_auc


def calculate_top_decile_precision(predictions, y_test):
    top_count = math.ceil(len(predictions) * 0.10)

    top_indices = predictions.argsort()[::-1][:top_count]

    return y_test.iloc[top_indices].mean()


def evaluate_model(model, X_test, y_test):
    predictions = model.predict_proba(X_test)[:, 1]

    test_auc = roc_auc_score(y_test, predictions)

    precision_top_decile = calculate_top_decile_precision(
        predictions, y_test
    )

    return test_auc, precision_top_decile


def extract_features_target(data, feature_columns):
    labelled_data = data.dropna(
        subset=["label_churn"]
    ).copy()

    X = labelled_data[feature_columns]
    y = labelled_data["label_churn"].astype(int)

    return X, y

def evaluate_baseline(test_data):
    baseline_results = predict_baseline(test_data)

    baseline_predictions = baseline_results[
        "baseline_prediction"
    ].to_numpy()

    y_test = test_data["label_churn"].astype(int)

    baseline_precision = calculate_top_decile_precision(
        baseline_predictions, y_test
    )

    return baseline_precision

def should_promote_model(precision_top_decile, baseline_precision):
    required_precision = 1.10 * baseline_precision

    return bool(
        precision_top_decile >= required_precision
    )

def run_training_pipeline(
    data,
    feature_columns,
    train_end
):

    train_data, valid_data, test_data = time_split_training(
        data,
        train_end
    )

    X_train, y_train = extract_features_target(
        train_data, feature_columns
    )

    X_valid, y_valid = extract_features_target(
        valid_data, feature_columns
    )

    X_test, y_test = extract_features_target(
        test_data, feature_columns
    )

    weight_pos = calculate_class_weight(y_train)

    model, valid_auc = train_lightgbm(
        X_train,
        y_train,
        X_valid,
        y_valid,
        weight_pos
    )

    test_auc, precision_top_decile = evaluate_model(
        model,
        X_test,
        y_test
    )

    baseline_precision = evaluate_baseline(test_data)

    promote = should_promote_model(
        precision_top_decile,
        baseline_precision
    )

    return {
        "model": model,
        "valid_auc": valid_auc,
        "test_auc": test_auc,
        "precision_top_decile": precision_top_decile,
        "baseline_precision": baseline_precision,
        "promote": promote
    }
