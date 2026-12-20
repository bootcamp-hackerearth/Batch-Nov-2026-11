"""PY-04: Retention Journey Eligibility, Offer Mapping & Control Split (F-06, F-07, R-04, R-05, R-07 | Tests: T-05, T-06)."""

import random

from churn.config import (
    CONTROL_PCT,
    CONTROL_PCT_MAX,
    CONTROL_PCT_MIN,
    ELIGIBLE_BANDS,
    OFFER_BY_REASON,
    RANDOM_SEED,
    SCORE_THRESHOLD,
)


def is_eligible_for_journey(
    score_row: dict, customer_row: dict, min_probability: float = SCORE_THRESHOLD
) -> bool:
    """Check whether a customer qualifies for a retention journey (R-04, R-07, T-05).

    Inputs:
        score_row: Score dict with `churn_probability` (float).
        customer_row: Customer dict with `value_band` (str) and `opted_out` (bool).
        min_probability: Minimum churn probability threshold (default `SCORE_THRESHOLD`).

    Returns:
        `True` iff `churn_probability >= min_probability`, `value_band in ELIGIBLE_BANDS`,
        and `opted_out is False`.
    """
    # TODO (PY-04):
    # 1. Check `score_row["churn_probability"] >= min_probability`.
    # 2. Check `customer_row["value_band"] in ELIGIBLE_BANDS`.
    # 3. Check `customer_row["opted_out"] is False`.
    return (
    score_row["churn_probability"] >= min_probability
    and customer_row["value_band"] in ELIGIBLE_BANDS
    and customer_row["opted_out"] is False
    )


def select_offer_code(top_reason_category: str) -> str:
    """Map a top churn reason category to an offer code (F-06).

    Inputs:
        top_reason_category: One of `'price'`, `'category'`, or `'recency'`.

    Returns:
        Offer code string (`'DISCOUNT_10'`, `'CATEGORY_REC'`, or `'REMINDER_VIP'`).
    """
    # TODO (PY-04):
    # 1. Map via `OFFER_BY_REASON.get(top_reason_category, "REMINDER_VIP")`.
    return OFFER_BY_REASON.get(top_reason_category, "REMINDER_VIP")


def create_campaign_assignments(
    scores: list[dict],
    customers: list[dict],
    campaign_id: str,
    control_pct: int = CONTROL_PCT,
    seed: int = RANDOM_SEED,
    entered_at: str = "2026-11-11",
) -> dict:
    """Filter eligible customers and split into treatment/control deterministically (F-07, R-05, T-06).

    Inputs:
        scores: List of score dicts from `score_customers`.
        customers: List of customer dicts.
        campaign_id: Campaign identifier string.
        control_pct: Control group percentage (must be in `[CONTROL_PCT_MIN, CONTROL_PCT_MAX]`).
        seed: Random seed for reproducible control holdout split (`random.Random(seed)`).
        entered_at: Entry date string (YYYY-MM-DD).

    Returns:
        Dict with keys: `campaign_id` (str), `eligible` (int), `treatment` (int),
        `control` (int), `assignments` (list of dicts with `customer_id`, `group`
        ('treatment' | 'control'), `offer_code`, `entered_at`).
    """
    # TODO (PY-04):
    # 1. Validate `CONTROL_PCT_MIN <= control_pct <= CONTROL_PCT_MAX`; raise `ValueError` if out of range.
    # 2. Index `customers` by `customer_id` and filter `scores` using `is_eligible_for_journey`.
    # 3. Use `rng = random.Random(seed)` to deterministically assign `control` vs `treatment`.
    # 4. Attach `select_offer_code(score_row["top_reason_category"])` (or None for control) and return summary dict.
    
    # 1. Validate control percentage
    if not CONTROL_PCT_MIN <= control_pct <= CONTROL_PCT_MAX:
        raise ValueError("control_pct must be between 10 and 50")

    # 2. Create lookup dictionaries using customer_id
    customer_by_id = {
        customer["customer_id"]: customer
        for customer in customers
    }

    # 3. Find eligible customers
    eligible_scores = {}

    for score_row in scores:
        customer_id = score_row["customer_id"]

        customer_row = customer_by_id.get(customer_id)

        if customer_row is not None and is_eligible_for_journey(
            score_row, customer_row
        ):
            eligible_scores[customer_id] = score_row

    # 4. Sort eligible customer IDs
    eligible_ids = sorted(eligible_scores.keys())

    # 5. Calculate control group size
    control_count = round(
        len(eligible_ids) * control_pct / 100
    )

    # 6. Randomly select control customers
    rng = random.Random(seed)

    control_ids = set(
        rng.sample(eligible_ids, k=control_count)
    )

    # 7. Create campaign assignments
    assignments = []

    for customer_id in eligible_ids:
        score_row = eligible_scores[customer_id]

        if customer_id in control_ids:
            group = "control"
            offer_code = None
        else:
            group = "treatment"
            offer_code = select_offer_code(
                score_row["top_reason_category"]
            )

        assignments.append({
            "customer_id": customer_id,
            "group": group,
            "offer_code": offer_code,
            "entered_at": entered_at,
            "retained_90d": None
        })

    # 8. Return campaign summary
    return {
        "campaign_id": campaign_id,
        "eligible": len(eligible_ids),
        "treatment": len(eligible_ids) - control_count,
        "control": control_count,
        "assignments": assignments,
    }
