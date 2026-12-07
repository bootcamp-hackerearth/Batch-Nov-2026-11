
import pandas as pd
import pytest

from scoring.score import calculate_risk_score, ScoringError
from scoring.reasons import generate_risk_reasons


def sample_data(recency=20, frequency=10, email=0.8, sessions=20):
    return pd.DataFrame({
        "recency_days": [recency],
        "frequency_365d": [frequency],
        "email_open_rate_90d": [email],
        "app_sessions_30d": [sessions],
    })


@pytest.mark.parametrize(
    "values, expected",
    [
        ((70, 2, 0.10, 2), 1.0),
        ((20, 10, 0.8, 20), 0.0),
        ((70, 5, 0.8, 20), 0.40),
        ((20, 2, 0.8, 20), 0.30),
    ],
)
def test_calculate_risk_score(values, expected):
    result = calculate_risk_score(sample_data(*values))
    assert result.loc[0, "risk_score"] == expected


def test_generate_risk_reasons():
    result = generate_risk_reasons(sample_data(70, 2, 0.10, 2))
    assert len(result.loc[0, "risk_reasons"]) == 4


def test_risk_reasons_empty_for_low_risk():
    result = generate_risk_reasons(sample_data())
    assert result.loc[0, "risk_reasons"] == []


def test_scoring_missing_columns():
    with pytest.raises(ScoringError):
        calculate_risk_score(pd.DataFrame({"recency_days": [70]}))