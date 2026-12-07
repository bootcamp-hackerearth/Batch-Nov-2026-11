
import pandas as pd
import pytest

from features.label import create_churn_labels, DataValidationError


@pytest.mark.parametrize(
    "recency, frequency, expected",
    [
        (100, 5, 1),
        (30, 3, 0),
        (120, 0, 0),
        (90, 5, 0),
        (91, 5, 1),
    ],
)
def test_create_churn_labels(recency, frequency, expected):
    data = pd.DataFrame({
        "recency_days": [recency],
        "frequency_365d": [frequency],
    })

    result = create_churn_labels(data)
    assert result.loc[0, "label_churn"] == expected


def test_label_preserves_original_data():
    data = pd.DataFrame({
        "recency_days": [100],
        "frequency_365d": [3],
    })

    result = create_churn_labels(data)

    assert "label_churn" not in data.columns
    assert result.loc[0, "label_churn"] == 1


def test_label_missing_columns():
    with pytest.raises(DataValidationError):
        create_churn_labels(pd.DataFrame({"recency_days": [100]}))