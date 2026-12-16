"""PY-03 unit tests for churn/scoring.py (F-05, BR-01)."""

from churn.scoring import score_customers

# TODO (PY-03): Test score_customers filters to frequency_365d >= 1, bounds churn_probability to [0, 1],
#               and returns exactly 3 non-empty text reasons and a valid top_reason_category.
