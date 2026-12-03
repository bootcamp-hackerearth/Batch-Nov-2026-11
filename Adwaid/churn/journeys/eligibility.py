from Adwaid.churn.config import SCORE_THRESHOLD


def check_eligibility(churn_probability: float, value_band: str, reason: str = "recency") -> dict:
    is_eligible = (churn_probability >= SCORE_THRESHOLD) and (value_band in ("Gold", "Platinum"))
    if not is_eligible:
        return {"eligible": False, "offer_code": None}

    reason_key = (reason or "").lower()
    if "price" in reason_key or "discount" in reason_key:
        offer_code = "DISCOUNT_OFFER"
    elif "category" in reason_key:
        offer_code = "CATEGORY_OFFER"
    else:
        offer_code = "REMINDER_OFFER"

    return {"eligible": True, "offer_code": offer_code}