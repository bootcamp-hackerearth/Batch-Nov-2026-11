
import pandas as pd
import pytest

from churn.models.train import (
    time_split,
    split_features_target,
    calculate_positive_class_weight,
)


def test_time_split():
    df = pd.DataFrame({
        "snapshot_date": pd.to_datetime([
            "2026-01-31",
            "2026-02-28",
            "2026-03-31",
            "2026-04-30",
            "2026-05-31",
            "2026-06-30",
            "2026-07-31",
            "2026-08-31",
            "2026-09-30",
            "2026-10-31",
        ]),
        "customer_id": [
            "C1", "C2", "C3", "C4", "C5",
            "C6", "C7", "C8", "C9", "C10"
        ],
    })

    train, valid, test = time_split(
        df,
        train_end="2026-10-31",
        valid_months=2,
        test_months=2,
    )

    assert len(train) == 6
    assert len(valid) == 2
    assert len(test) == 2


def test_split_features_target():
    df = pd.DataFrame({
        "customer_id": ["C1", "C2"],
        "snapshot_date": pd.to_datetime([
            "2026-01-31",
            "2026-02-28"
        ]),
        "recency_days": [30, 90],
        "frequency_365d": [5, 2],
        "label_churn": [0, 1],
    })

    X, y = split_features_target(df)

    assert list(X.columns) == [
        "recency_days",
        "frequency_365d"
    ]
    assert y.tolist() == [0, 1]


def test_calculate_positive_class_weight():
    y = pd.Series([1, 1, 0, 0, 0, 0])

    result = calculate_positive_class_weight(y)

    assert result == 2.0


def test_positive_class_weight_without_positive_samples():
    y = pd.Series([0, 0, 0])

    with pytest.raises(ValueError):
        calculate_positive_class_weight(y)
