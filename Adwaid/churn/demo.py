from Adwaid.churn.config import CONTROL_PCT, GUARDRAIL_PCT, RANDOM_SEED, SCORE_THRESHOLD
from Adwaid.churn.features.features import build_snapshot_feature, filter_without_leakage
from Adwaid.churn.features.label import compute_churn_label
from Adwaid.churn.journeys.assign import assign_group, summarize_groups
from Adwaid.churn.journeys.eligibility import check_eligibility
from Adwaid.churn.models.baseline import predict_baseline_churn
from Adwaid.churn.models.registry import ModelRegistry, is_eligible_for_promotion
from Adwaid.churn.reporting.guardrail import check_guardrail, compute_expected_value_saved
from Adwaid.churn.reporting.uplift import UpliftSummary, compute_uplift
from Adwaid.churn.utils import iter_batches, log_step


@log_step
def run_pipeline_demo() -> None:
    snapshot_date = "2026-10-01"
    customers_raw = [
        {
            "customer_id": "C001",
            "tier": "Gold",
            "spend_12m": 5000.0,
            "opted_out": False,
            "txns": [
                {"order_date": "2026-05-01", "amount": 2000.0, "is_discount": False, "category": "Grocery"},
                {"order_date": "2026-06-10", "amount": 3000.0, "is_discount": True, "category": "Home"},
                {"order_date": "2026-10-08", "amount": 9000.0, "is_discount": False, "category": "Electronics"},
            ],
        },
        {
            "customer_id": "C002",
            "tier": "Platinum",
            "spend_12m": 4000.0,
            "opted_out": False,
            "txns": [
                {"order_date": "2026-04-20", "amount": 4000.0, "is_discount": False, "category": "Travel"},
            ],
        },
        {
            "customer_id": "C003",
            "tier": "Silver",
            "spend_12m": 2500.0,
            "opted_out": False,
            "txns": [
                {"order_date": "2026-09-15", "amount": 2500.0, "is_discount": False, "category": "Grocery"},
            ],
        },
        {
            "customer_id": "C004",
            "tier": "Gold",
            "spend_12m": 3200.0,
            "opted_out": True,
            "txns": [
                {"order_date": "2026-05-15", "amount": 3200.0, "is_discount": True, "category": "Home"},
            ],
        },
    ]

    print(
        f"Config -> THRESHOLD={SCORE_THRESHOLD}, CONTROL_PCT={CONTROL_PCT}, "
        f"GUARDRAIL_PCT={GUARDRAIL_PCT}, SEED={RANDOM_SEED}"
    )

    eligible_for_journey: list[dict] = []
    scored_treated: list[dict] = []

    for batch in iter_batches(customers_raw, batch_size=2):
        for cust in batch:
            safe_txns = filter_without_leakage(cust["txns"], snapshot_date)
            dates = [t["order_date"] for t in safe_txns]
            label = compute_churn_label(snapshot_date, dates)
            feat = build_snapshot_feature(cust["customer_id"], snapshot_date, safe_txns, label_churn=True)
            recency = feat.recency_days if feat.recency_days is not None else 365
            score = predict_baseline_churn(recency, feat.frequency_365d)
            elig = check_eligibility(score, cust["tier"])

            print(
                f"{cust['customer_id']} | label={label} | freq={feat.frequency_365d} | "
                f"recency={feat.recency_days} | score={score:.2f} | eligible={elig['eligible']}"
            )

            if elig["eligible"]:
                eligible_for_journey.append(
                    {
                        "customer_id": cust["customer_id"],
                        "offer_code": elig["offer_code"],
                        "opted_out": cust["opted_out"],
                        "churn_probability": score,
                        "spend_12m": cust["spend_12m"],
                    }
                )

    candidate_model = ModelRegistry(
        version="v1.0-demo",
        trained_at="2026-10-01T00:00:00Z",
        roc_auc=0.84,
        precision=0.34,
        features=["recency_days", "frequency_365d", "monetary_365d"],
        artifact_path="models/v1_demo.pkl",
    )
    print("Model eligible for promotion (baseline 0.28):", is_eligible_for_promotion(candidate_model, 0.28))

    assignments = assign_group(eligible_for_journey, control_pct=CONTROL_PCT, seed=RANDOM_SEED)
    print("Group summary:", summarize_groups(assignments))

    for item in eligible_for_journey:
        if not item["opted_out"]:
            scored_treated.append(item)

    evs = compute_expected_value_saved(scored_treated)
    guardrail = check_guardrail(offer_cost=250.0, expected_value_saved=evs, guardrail_pct=GUARDRAIL_PCT)
    print("Expected Value Saved:", evs, "| Guardrail:", guardrail)

    uplift_base = compute_uplift(retained_treatment=65, n_treatment=100, retained_control=50, n_control=100)
    uplift_summary = UpliftSummary(uplift_base, sample_size=200)
    print("Uplift:", str(uplift_base), "|", repr(uplift_summary))


if __name__ == "__main__":
    run_pipeline_demo()