"""Customer cohort and eligibility helpers using lists, tuples, sets, and dicts (RET-CP-05)."""

RISK_TIERS: tuple[tuple[str, float, float], ...] = (
    ("high", 0.65, 1.00),
    ("medium", 0.40, 0.65),
    ("low", 0.00, 0.40),
)


def classify_risk_tier(score: float) -> str:
    """Map a churn probability score into a risk tier using RISK_TIERS bounds."""
    for tier, low, high in RISK_TIERS:
        if low <= score <= high:
            return tier
    raise ValueError(f"Score {score} out of valid range [0.0, 1.0].")


def build_customer_index(records: list[dict]) -> dict[str, dict]:
    """Index customer records by uppercase customer_id for O(1) lookup."""
    return {rec["customer_id"].strip().upper(): rec for rec in records}


def get_eligible_targets(
    high_risk_ids: list[str],
    enrolled_pairs: list[tuple[str, str]],
) -> set[str]:
    """Return deduplicated high-risk customer IDs not yet enrolled in any campaign."""
    high_risk_set = {cid.strip().upper() for cid in high_risk_ids}
    enrolled_set = {cid.strip().upper() for _, cid in enrolled_pairs}
    return high_risk_set - enrolled_set


def summarize_tiers(records: list[dict]) -> dict[str, int]:
    """Count customers per risk tier."""
    counts: dict[str, int] = {"high": 0, "medium": 0, "low": 0}
    for rec in records:
        tier = classify_risk_tier(float(rec["score"]))
        counts[tier] += 1
    return counts


if __name__ == "__main__":
    sample_records = [
        {"customer_id": "cust-01", "score": 0.82},
        {"customer_id": "cust-02", "score": 0.50},
        {"customer_id": "cust-03", "score": 0.71},
        {"customer_id": "cust-04", "score": 0.18},
    ]
    enrolled = [("CAMP-01", "CUST-01")]

    index = build_customer_index(sample_records)
    eligible = get_eligible_targets(["cust-01", "cust-03", "cust-03"], enrolled)
    print("Indexed CUST-02:", index["CUST-02"])
    print("Eligible targets:", sorted(eligible))
    print("Tier summary:", summarize_tiers(sample_records))
