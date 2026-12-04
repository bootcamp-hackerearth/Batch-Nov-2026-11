from Adwaid.churn.config import SCORE_THRESHOLD

ELIGIBLE_TIERS = {"Gold", "Platinum"}


def check_eligibility(
    churn_probability: float,
    tier: str,
    threshold: float = SCORE_THRESHOLD,
) -> dict:
    if churn_probability >= threshold and tier in ELIGIBLE_TIERS:
        return {"eligible": True, "offer_code": "REMINDER_OFFER"}
    return {"eligible": False, "offer_code": None}


if __name__ == "__main__":
    sample_customers = [
        (0.75, "Gold"),
        (0.62, "Platinum"),
        (0.85, "Silver"),
        (0.40, "Gold"),
    ]
    for prob, tier in sample_customers:
        print(f"prob={prob}, tier={tier} -> {check_eligibility(prob, tier)}")