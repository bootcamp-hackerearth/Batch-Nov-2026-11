import pandas as pd
import pytest
from models.baseline import (
    predict_baseline,
    ModelRegistry,
    ModelPromotionError,
    promote_model,
)

@pytest.mark.parametrize(
    "recency, frequency, expected",
    [
        (70, 2, 1),
        (60, 2, 0),
        (90, 1, 1),
        (90, 5, 0),
    ],
)
def test_baseline_predictions(recency, frequency, expected):
    data = pd.DataFrame({
        "recency_days": [recency],
        "frequency_365d": [frequency],
    })

    result = predict_baseline(data)
    assert result.loc[0, "baseline_prediction"] == expected

def test_baseline_empty_dataset():
    data = pd.DataFrame({
        "recency_days": [],
        "frequency_365d": [],
    })

    result = predict_baseline(data)
    assert result.empty
    assert "baseline_prediction" in result.columns


def test_model_promotion_success():
    candidate = ModelRegistry("Churn Model", "2.0", is_active=False)

    result = promote_model(candidate, 0.50, 0.55)

    assert result.is_active
    assert result.metrics["top_decile_precision"] == 0.55


def test_model_promotion_rejected():
    candidate = ModelRegistry("Churn Model", "2.0", is_active=False)

    with pytest.raises(ModelPromotionError):
        promote_model(candidate, 0.50, 0.54)


def test_invalid_precision_rejected():
    candidate = ModelRegistry("Churn Model", "2.0", is_active=False)

    with pytest.raises(ModelPromotionError):
        promote_model(candidate, 0.50, 1.5)