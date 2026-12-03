import pandas as pd
from models.train import time_split_training, calculate_class_weight
from models.train import train_lightgbm
from models.train import evaluate_model,extract_features_target,should_promote_model,run_training_pipeline

def test_time_split_training():
    data = pd.DataFrame({
        "snapshot_date": pd.to_datetime([
            "2025-01-31",
            "2025-12-30",
            "2026-01-31",
            "2026-02-28",
            "2026-03-31",
            "2026-04-30",
            "2026-05-31"
        ])
    })

    train, valid, test = time_split_training(
        data,
        train_end="2026-04-30"
    )

    assert len(train) == 2
    assert len(valid) == 2
    assert len(test) == 2
    assert train["snapshot_date"].max() < valid["snapshot_date"].min()
    assert valid["snapshot_date"].max() < test["snapshot_date"].min()

def test_calculate_class_weight():
    y = pd.Series([0] * 900 + [1] * 100)
    weight = calculate_class_weight(y)
    assert weight == 9

def test_train_lightgbm():
    from sklearn.datasets import make_classification
    X, y = make_classification(
        n_samples=500,
        n_features=5,
        n_informative=3,
        n_redundant=0,
        random_state=42
    )

    X_train, X_valid = X[:400], X[400:]
    y_train, y_valid = y[:400], y[400:]

    weight = calculate_class_weight(
        pd.Series(y_train)
    )

    model, valid_auc = train_lightgbm(
        X_train,
        y_train,
        X_valid,
        y_valid,
        weight
    )
    assert model is not None
    assert 0 <= valid_auc <= 1


def test_evaluate_model():
    from sklearn.datasets import make_classification
    from sklearn.model_selection import train_test_split

    X, y = make_classification(
        n_samples=500,
        n_features=5,
        n_informative=3,
        n_redundant=0,
        random_state=42
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    weight = calculate_class_weight(
        pd.Series(y_train)
    )

    model, _ = train_lightgbm(
        X_train,
        y_train,
        X_test,
        y_test,
        weight
    )

    y_test = pd.Series(y_test)
    test_auc, precision = evaluate_model(
        model,
        X_test,
        y_test
    )
    assert 0 <= test_auc <= 1
    assert 0 <= precision <= 1

def test_extract_features_target():
    data = pd.DataFrame({
        "recency_days": [10, 20, 30],
        "frequency_365d": [5, 3, 1],
        "label_churn": [0, 1, None]
    })

    X, y = extract_features_target(
        data,
        ["recency_days", "frequency_365d"]
    )

    assert list(X.columns) == ["recency_days", "frequency_365d"]
    assert len(X) == 2
    assert len(y) == 2
    assert list(y) == [0, 1]

def test_should_promote_model():
    assert should_promote_model(0.25, 0.20) is True
    assert should_promote_model(0.20, 0.20) is False

def test_run_training_pipeline():
    from sklearn.datasets import make_classification

    X, y = make_classification(
        n_samples=600,
        n_features=5,
        n_informative=3,
        n_redundant=0,
        random_state=42
    )

    data = pd.DataFrame(
        X,
        columns=["f1", "f2", "f3", "f4", "f5"]
    )

    data["label_churn"] = y

    dates = [
        "2025-11-30",
        "2025-12-30",
        "2026-01-31",
        "2026-02-28",
        "2026-03-31",
        "2026-04-30"
    ]

    data["snapshot_date"] = [
        pd.Timestamp(dates[i // 100])
        for i in range(600)
    ]

    data["recency_days"] = [
        70 if i % 2 == 0 else 30
        for i in range(600)
    ]

    data["frequency_365d"] = [
        1 if i % 2 == 0 else 3
        for i in range(600)
    ]

    result = run_training_pipeline(
        data=data,
        feature_columns=["f1", "f2", "f3", "f4", "f5"],
        train_end="2026-04-30",
    )

    assert result["model"] is not None
    assert 0 <= result["valid_auc"] <= 1
    assert 0 <= result["test_auc"] <= 1
    assert 0 <= result["precision_top_decile"] <= 1
    assert isinstance(result["promote"], bool)