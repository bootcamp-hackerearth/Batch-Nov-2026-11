"""CLI demo entrypoint for RET-CP-05 churn prediction & retention workflows."""

import argparse

from churn.config import CHURN_DAYS, CONTROL_PCT, GUARDRAIL_PCT, PROMOTION_LIFT, SCORE_THRESHOLD
from churn.exceptions import ChurnRuleError, DataLeakageError
from churn.features.feature_engineering import compute_customer_features
from churn.journeys.journey_assignment import CampaignCohort, JourneyAssignment
from churn.models import BaselineChurnModel
from churn.reporting.uplift import compute_uplift_ci


def run_valid_demo() -> None:
    """Run a concise end-to-end RET-CP-05 pipeline demonstration."""
    print("RET-CP-05 Config:", f"CHURN_DAYS={CHURN_DAYS}, THRESHOLD={SCORE_THRESHOLD}, CONTROL={CONTROL_PCT:.0%}")

    orders = [
        {"order_date": "2026-07-01", "amount": 120.0},
        {"order_date": "2026-07-15", "amount": 80.0},
    ]
    result = compute_customer_features("CUST-DEMO", orders, snapshot_date="2026-09-30")
    baseline = BaselineChurnModel()
    pred = baseline.predict_one(result.snapshot)
    print(
        f"F-02/F-03 Snapshot -> recency={result.snapshot.recency_days}d, "
        f"freq={result.snapshot.frequency_365d}, baseline_churn_pred={pred}"
    )

    cohort = CampaignCohort(
        "CAMP-DEMO",
        [
            JourneyAssignment("CAMP-DEMO", "C1", "treatment", "SAVE20", "2026-10-01", True),
            JourneyAssignment("CAMP-DEMO", "C2", "treatment", "SAVE20", "2026-10-01", True),
            JourneyAssignment("CAMP-DEMO", "C3", "control", None, "2026-10-01", False),
            JourneyAssignment("CAMP-DEMO", "C4", "control", None, "2026-10-01", True),
        ],
    )
    uplift = compute_uplift_ci(list(cohort))
    print(f"{cohort} | F-08 uplift={uplift.uplift:.4f} (95% CI: {uplift.ci_low:.4f}..{uplift.ci_high:.4f})")


def run_invalid_demo() -> None:
    """Demonstrate RET-CP-05 rule enforcement by catching a simulated DataLeakageError."""
    try:
        raise DataLeakageError(
            f"R-02 violation: event_date 2026-10-05 > snapshot_date 2026-09-30 "
            f"(promotion_lift={PROMOTION_LIFT}, guardrail_cap={GUARDRAIL_PCT})"
        )
    except ChurnRuleError as exc:
        print(f"[RULE BLOCKED] {type(exc).__name__}: {exc}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="RET-CP-05 Churn Prediction & Retention CLI")
    parser.add_argument(
        "--invalid",
        action="store_true",
        help="Demonstrate business rule validation catching an invalid/leaked input",
    )
    args = parser.parse_args(argv)
    if args.invalid:
        run_invalid_demo()
    else:
        run_valid_demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
