"""End-to-end RET-CP-05 CLI entrypoint executing stages T-01 through T-08 (S1-T45)."""

import argparse
from datetime import date
import sys

from churn.config import (
    ACTIVE_DAYS,
    CHURN_DAYS,
    CONTROL_PCT,
    GUARDRAIL_PCT,
    PROMOTION_LIFT,
    RANDOM_SEED,
    SCORE_THRESHOLD,
)
from churn.data.customer_registry import build_customer_index
from churn.exceptions import (
    ChurnRuleError,
    DataLeakageError,
    GuardrailExceededError,
)
from churn.features.feature_engineering import compute_customer_features
from churn.features.snapshot_feature import SnapshotFeature
from churn.journeys.journey_assignment import CampaignCohort, JourneyAssignment
from churn.models import BaselineChurnModel, LightGBMChurnClassifier, time_split_snapshots
from churn.reporting.uplift import compute_uplift_ci
from churn.scoring.score import Score


def _build_training_dataset() -> list[SnapshotFeature]:
    """Create deterministic labeled snapshots for F-04 time-split and R-03 demo."""
    rows: list[SnapshotFeature] = []
    for idx in range(30):
        snap_dt = "2026-08-15" if idx < 20 else "2026-10-15"
        if idx % 3 == 0:
            rows.append(
                SnapshotFeature(
                    customer_id=f"TRAIN-{idx:03d}",
                    snapshot_date=snap_dt,
                    recency_days=45,
                    frequency_365d=4,
                    monetary_365d=120.0,
                    avg_basket_365d=30.0,
                    share_discount_orders_90d=0.25,
                    email_open_rate_90d=0.02,
                    app_sessions_30d=0,
                    loyalty_points_balance=100,
                    label_churn=1,
                )
            )
        elif idx % 3 == 1:
            rows.append(
                SnapshotFeature(
                    customer_id=f"TRAIN-{idx:03d}",
                    snapshot_date=snap_dt,
                    recency_days=75,
                    frequency_365d=2,
                    monetary_365d=950.0,
                    avg_basket_365d=475.0,
                    share_discount_orders_90d=0.10,
                    email_open_rate_90d=0.85,
                    app_sessions_30d=9,
                    loyalty_points_balance=1200,
                    label_churn=0,
                )
            )
        else:
            rows.append(
                SnapshotFeature(
                    customer_id=f"TRAIN-{idx:03d}",
                    snapshot_date=snap_dt,
                    recency_days=15,
                    frequency_365d=8,
                    monetary_365d=800.0,
                    avg_basket_365d=100.0,
                    share_discount_orders_90d=0.15,
                    email_open_rate_90d=0.70,
                    app_sessions_30d=8,
                    loyalty_points_balance=900,
                    label_churn=0,
                )
            )
    return rows


def run_pipeline(snapshot_date: str = "2026-11-30", simulate_invalid: bool = False) -> None:
    """Execute RET-CP-05 stages T-01 through T-08 in sequence."""
    snap_dt = date.fromisoformat(snapshot_date.strip())

    # T-01: Load configuration
    print(
        f"[T-01] Config loaded: CHURN_DAYS={CHURN_DAYS}, ACTIVE_DAYS={ACTIVE_DAYS}, "
        f"SCORE_THRESHOLD={SCORE_THRESHOLD}, CONTROL_PCT={CONTROL_PCT:.0%}, "
        f"GUARDRAIL_PCT={GUARDRAIL_PCT:.0%}, PROMOTION_LIFT={PROMOTION_LIFT:.0%}, SEED={RANDOM_SEED}"
    )

    # T-02: Sample customer & order ingestion
    customers = [
        {"customer_id": "CUST-101", "tier": "Gold", "opted_out": False},
        {"customer_id": "CUST-102", "tier": "Platinum", "opted_out": False},
        {"customer_id": "CUST-103", "tier": "Gold", "opted_out": True},
        {"customer_id": "CUST-104", "tier": "Silver", "opted_out": False},
    ]
    customer_index = build_customer_index(customers)
    sample_orders = [
        {"order_date": "2026-08-10", "amount": 220.0, "is_discounted": False},
        {"order_date": "2026-09-12", "amount": 180.0, "is_discounted": True},
    ]
    print(f"[T-02] Ingested {len(customer_index)} customers and {len(sample_orders)} orders.")

    # T-03: Leak-free SnapshotFeature creation (Rule R-02)
    if simulate_invalid:
        raise DataLeakageError(
            f"Rule R-02 violation: order_date 2026-12-15 > snapshot_date {snap_dt.isoformat()}."
        )
    feat_result = compute_customer_features(
        customer_id="CUST-101",
        orders=sample_orders,
        snapshot_date=snap_dt,
        email_open_rate_90d=0.12,
        app_sessions_30d=1,
        loyalty_points_balance=450,
    )
    print(f"[T-03] Leak-free snapshot: {feat_result.snapshot.summary_line()}")

    # T-04: Baseline vs ML model promotion check (Rule R-03)
    dataset = _build_training_dataset()
    train_snaps, _, test_snaps = time_split_snapshots(dataset, train_cutoff="2026-09-30")
    baseline = BaselineChurnModel()
    clf = LightGBMChurnClassifier(model_version="v1.0.0").fit(train_snaps)
    r03 = clf.evaluate_against_baseline(test_snaps, baseline=baseline, min_lift=0.10)
    print(
        f"[T-04] Model check (R-03): baseline={r03['baseline_top_decile_precision']:.2f}, "
        f"ml={r03['model_top_decile_precision']:.2f}, lift={r03['lift']:+.2f}, passed={r03['passed_r03']}"
    )

    # T-05: Score generation with top 3 reasons
    prob = clf.predict_proba([feat_result.snapshot])[0]
    score = Score(
        customer_id=feat_result.snapshot.customer_id,
        score_date=snap_dt.isoformat(),
        churn_probability=round(prob, 4),
        reason_1=f"High recency ({feat_result.snapshot.recency_days}d)",
        reason_2="Low 90d email open rate (12%)",
        reason_3="Low 30d app sessions (1)",
        model_version=clf.model_version,
    )
    print(f"[T-05] {score.format_alert()}")

    # T-06: Journey enrollment enforcing R-04, R-05 (20% holdout), and R-07 (opt-out)
    eligible = [
        cid
        for cid, rec in customer_index.items()
        if rec["tier"] in ("Gold", "Platinum") and not rec["opted_out"]
    ]
    cohort = CampaignCohort(
        "CAMP-NOV-2026",
        [
            JourneyAssignment("CAMP-NOV-2026", "CUST-101", "treatment", "SAVE20", snap_dt.isoformat(), True),
            JourneyAssignment("CAMP-NOV-2026", "CUST-102", "treatment", "SAVE20", snap_dt.isoformat(), True),
            JourneyAssignment("CAMP-NOV-2026", "CUST-201", "treatment", "SAVE20", snap_dt.isoformat(), False),
            JourneyAssignment("CAMP-NOV-2026", "CUST-202", "control", None, snap_dt.isoformat(), False),
            JourneyAssignment("CAMP-NOV-2026", "CUST-203", "control", None, snap_dt.isoformat(), True),
        ],
    )
    print(
        f"[T-06] Eligible={eligible} (CUST-103 opted out R-07, CUST-104 Silver R-04) | {cohort}"
    )

    # T-07: 8% campaign cost guardrail check (Rule R-06)
    offer_cost = 320.0
    expected_value_saved = 5000.0
    cost_ratio = offer_cost / expected_value_saved
    if cost_ratio > 0.08:
        raise GuardrailExceededError(f"Rule R-06 violation: cost ratio {cost_ratio:.2%} > 8.00% cap.")
    print(f"[T-07] Guardrail check (R-06): offer_cost_ratio={cost_ratio:.2%} <= 8.00% cap [PASS]")

    # T-08: 90-day uplift & 95% confidence interval report
    uplift = compute_uplift_ci(list(cohort))
    print(
        f"[T-08] Uplift report (F-08): treat={uplift.treatment_rate:.2%}, "
        f"ctrl={uplift.control_rate:.2%}, uplift={uplift.uplift:+.4f}, "
        f"95% CI=[{uplift.ci_low:.4f}, {uplift.ci_high:.4f}]"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="RET-CP-05 End-to-End Churn & Retention CLI")
    parser.add_argument(
        "--snapshot-date",
        default="2026-11-30",
        help="ISO snapshot date D (default: 2026-11-30)",
    )
    parser.add_argument(
        "--invalid",
        action="store_true",
        help="Simulate a Rule R-02 data leakage violation and exit cleanly with code 1",
    )
    args = parser.parse_args(argv)

    try:
        run_pipeline(snapshot_date=args.snapshot_date, simulate_invalid=args.invalid)
        return 0
    except (ChurnRuleError, ValueError) as exc:
        print(f"[VALIDATION ERROR] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
