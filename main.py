"""End-to-end RET-CP-05 Pure Python Pipeline Runner."""

from churn.data_features import build_snapshot_features
from churn.journeys import create_campaign_assignments
from churn.model_gate import evaluate_promotion_gate, predict_baseline_churn
from churn.reporting import calculate_uplift_report, evaluate_cost_guardrail
from churn.sample_data import SAMPLE_CUSTOMERS, SAMPLE_TRANSACTIONS, SNAPSHOT_DATE
from churn.scoring import score_customers


def run_pipeline() -> None:
    print("=== RET-CP-05 Churn Prediction & Retention Pipeline ===")
    features = build_snapshot_features(SAMPLE_CUSTOMERS, SAMPLE_TRANSACTIONS, SNAPSHOT_DATE)
    print(f"[1] Snapshot features built: {len(features)} customers")

    baseline_flags = [predict_baseline_churn(f) for f in features]
    gate = evaluate_promotion_gate(model_precision=0.31, baseline_precision=0.28)
    print(
        f"[2] Baseline churn flags: {sum(baseline_flags)}/{len(features)} "
        f"| Model promoted: {gate['promoted']} (lift={gate['lift_ratio']})"
    )

    scores = score_customers(features, score_date=SNAPSHOT_DATE)
    print(f"[3] Weekly scores generated: {len(scores)} customers")

    campaign = create_campaign_assignments(
        scores, SAMPLE_CUSTOMERS, campaign_id="CMP-2026-Q4-01"
    )
    print(
        f"[4] Campaign {campaign['campaign_id']}: eligible={campaign['eligible']}, "
        f"treatment={campaign['treatment']}, control={campaign['control']}"
    )

    uplift = calculate_uplift_report(180, 1000, 150, 1000)
    guardrail = evaluate_cost_guardrail(offer_cost=6500.0, expected_value_saved=100000.0)
    print(
        f"[5] Uplift={uplift['uplift']} (95% CI: {uplift['ci_low']}..{uplift['ci_high']}) "
        f"| Guardrail OK: {guardrail['guardrail_ok']}"
    )


if __name__ == "__main__":
    run_pipeline()
