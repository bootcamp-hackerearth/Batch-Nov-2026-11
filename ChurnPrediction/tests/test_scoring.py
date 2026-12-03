import numpy as np
import pandas as pd
from scoring.score import score_active_customers

class MockModel:
    def predict_proba(self, X):
        return np.array([
            [0.2, 0.8],
            [0.7, 0.3]
        ])

class MockExplainer:
    def __init__(self, model):
        pass

    def shap_values(self, X):
        return np.array([
            [0.8, 0.5, -0.2, 0.1],
            [0.1, 0.7, 0.3, -0.4]
        ])

def test_score_active_customers(monkeypatch):
    import scoring.score as scoring_module

    monkeypatch.setattr(
        scoring_module.shap,
        "TreeExplainer",
        MockExplainer
    )

    data = pd.DataFrame({
        "customer_id": ["C001", "C002", "C003"],
        "frequency_365d": [5, 2, 0],
        "recency_days": [75, 30, 120],
        "monetary_365d": [5000, 2000, 0],
        "avg_basket_365d": [1000, 1000, 0]
    })

    feature_columns = [
        "recency_days",
        "frequency_365d",
        "monetary_365d",
        "avg_basket_365d"
    ]

    scores = score_active_customers(
        data=data,
        model=MockModel(),
        feature_columns=feature_columns,
        score_date=pd.Timestamp("2026-12-02"),
        model_version="v1"
    )

    assert len(scores) == 2
    assert scores[0].customer_id == "C001"
    assert scores[1].customer_id == "C002"
    assert scores[0].churn_probability == 0.8
    assert scores[1].churn_probability == 0.3
    assert scores[0].score_date == pd.Timestamp("2026-12-02").date()
    assert scores[0].model_version == "v1"
    assert scores[0].reason_1 != ""
    assert scores[0].reason_2 != ""
    assert scores[0].reason_3 != ""

def test_no_active_customers(monkeypatch):
    import scoring.score as scoring_module

    monkeypatch.setattr(
        scoring_module.shap,
        "TreeExplainer",
        MockExplainer
    )

    data = pd.DataFrame({
        "customer_id": ["C001"],
        "frequency_365d": [0],
        "recency_days": [120],
        "monetary_365d": [0],
        "avg_basket_365d": [0]
    })

    scores = score_active_customers(
        data=data,
        model=MockModel(),
        feature_columns=[
            "recency_days",
            "frequency_365d",
            "monetary_365d",
            "avg_basket_365d"
        ],
        score_date=pd.Timestamp("2026-12-02"),
        model_version="v1"
    )

    assert scores == []




def test_scoring_with_real_lightgbm_model():
    from sklearn.datasets import make_classification
    from sklearn.model_selection import train_test_split

    from models.train import calculate_class_weight, train_lightgbm

    feature_columns = [
        "recency_days",
        "frequency_365d",
        "monetary_365d",
        "avg_basket_365d"
    ]

    X, y = make_classification(
        n_samples=500,
        n_features=4,
        n_informative=3,
        n_redundant=0,
        random_state=42
    )

    X = pd.DataFrame(X, columns=feature_columns)

    X["frequency_365d"] = (
        X["frequency_365d"].abs() * 10 + 1
    )

    X_train, X_valid, y_train, y_valid = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    weight = calculate_class_weight(pd.Series(y_train))

    model, _ = train_lightgbm(
        X_train, y_train, X_valid, y_valid, weight
    )

    scoring_data = X_valid.copy()
    scoring_data["customer_id"] = [
        f"C{i:03d}" for i in range(len(scoring_data))
    ]

    scores = score_active_customers(
        data=scoring_data,
        model=model,
        feature_columns=feature_columns,
        score_date=pd.Timestamp("2026-12-02"),
        model_version="v1"
    )

    assert len(scores) == len(scoring_data)

    for score in scores:
        assert 0 <= score.churn_probability <= 1
        assert score.reason_1
        assert score.reason_2
        assert score.reason_3