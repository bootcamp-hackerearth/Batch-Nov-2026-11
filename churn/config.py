"""Locked configuration constants for RET-CP-05 (TDD Section 19 & BRD Section 17)."""

CHURN_DAYS = 90                  # R-01: No purchase in 90 days after snapshot
ACTIVE_DAYS = 365                # R-01 / F-05: >=1 purchase in 365 days before snapshot
SCORE_THRESHOLD = 0.60           # R-04: Minimum churn_probability for journey entry
ELIGIBLE_BANDS = ("Gold", "Platinum")  # R-04: Allowed customer value bands
CONTROL_PCT = 20                 # R-05: Default control group %
CONTROL_PCT_MIN = 10             # R-05: Minimum allowed control %
CONTROL_PCT_MAX = 50             # R-05: Maximum allowed control %
GUARDRAIL_PCT = 0.08             # R-06: Max offer cost as fraction of expected value saved (8%)
PROMOTION_LIFT = 1.10            # R-03: Model must beat baseline top-decile precision by >=10%
RANDOM_SEED = 42                 # F-07 / T-06: Fixed seed for reproducible splits

OFFER_BY_REASON = {
    "price": "DISCOUNT_10",
    "category": "CATEGORY_REC",
    "recency": "REMINDER_VIP",
}
