"""PY-01 unit tests for churn/data_features.py (T-01, T-02)."""

from churn.data_features import build_snapshot_features, compute_churn_label

# TODO (PY-01 / T-01): Test compute_churn_label returns True (churned), False (retained), and None (inactive).
# TODO (PY-01 / T-02): Test build_snapshot_features excludes future transactions (purchase_date > snapshot_date).
