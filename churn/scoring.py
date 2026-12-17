"""PY-03: Customer Churn Scoring & Reason Generation (F-05, BR-01)."""


def score_customers(
    snapshot_features: list[dict], score_date: str, model_version: str = "lgbm_v1.0"
) -> list[dict]:
    """Score active customers with churn probability and 3 human-readable reasons.

    Inputs:
        snapshot_features: List of F-02 feature dicts (each must include `customer_id`,
            `frequency_365d`, `recency_days`, `share_discount_orders_90d`, `categories_bought_365d`,
            `email_open_rate_90d`, `app_sessions_30d`).
        score_date: Scoring run date (YYYY-MM-DD).
        model_version: Model identifier string.

    Returns:
        List of score dicts for active customers (`frequency_365d >= 1`), each with keys:
        `customer_id`, `score_date`, `churn_probability` (float in [0.0, 1.0]),
        `reasons` (list of 3 non-empty text strings), `top_reason_category`
        ('price' | 'category' | 'recency'), `model_version`.
    """
    # TODO (PY-03):
    # 1. Filter to active customers where `row["frequency_365d"] >= 1` (F-05).
    # 2. Compute deterministic `churn_probability` clamped to [0.0, 1.0] from feature signals.
    # 3. Derive 3 ranked text `reasons` and set `top_reason_category` ('price', 'category', or 'recency').
    # 4. Return list of score dicts matching the locked schema.
    return [
        {
            "customer_id": row["customer_id"],
            "score_date": score_date,
            "churn_probability": 0.75,
            "reasons": [
                "Placeholder reason 1",
                "Placeholder reason 2",
                "Placeholder reason 3",
            ],
            "top_reason_category": "recency",
            "model_version": model_version,
        }
        for row in snapshot_features
    ]
