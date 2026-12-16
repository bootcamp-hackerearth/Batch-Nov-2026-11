"""PY-04 unit tests for churn/journeys.py (T-05, T-06)."""

from churn.journeys import create_campaign_assignments, is_eligible_for_journey, select_offer_code

# TODO (PY-04 / T-05): Test is_eligible_for_journey (score >= 0.60, Gold/Platinum, opted_out=False).
# TODO (PY-04 / T-06): Test create_campaign_assignments validates control_pct (10..50) and splits deterministically with seed.
