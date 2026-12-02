def check_eligibility(
    churn_probability: float,
    customer_value_band: str,
    top_reason: str = "recency",
    min_prob: float = 0.60,
) -> dict[str, object]:
    eligible = churn_probability >= min_prob and customer_value_band in {"Gold", "Platinum"}
    if not eligible:
        return {"eligible": False, "offer_code": None}

    reason = top_reason.lower()
    if "price" in reason or "discount" in reason:
        offer = "DISCOUNT_OFFER"
    elif "category" in reason:
        offer = "CATEGORY_RECOMMENDATION"
    else:
        offer = "REMINDER_OFFER"

    return {"eligible": True, "offer_code": offer}


if __name__ == "__main__":
    print(check_eligibility(0.75, "Gold", "price discount"))