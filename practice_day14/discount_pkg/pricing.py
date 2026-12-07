"""Loyalty tier discount pricing utilities (S1-T41)."""

TIER_DISCOUNTS: dict[str, float] = {
    "silver": 0.05,
    "gold": 0.10,
    "platinum": 0.15,
}


def apply_loyalty_discount(amount: float, tier: str) -> float:
    """Apply a loyalty-tier discount to a positive purchase amount.

    Args:
        amount: Non-negative purchase total before discount.
        tier: Customer loyalty tier ('silver', 'gold', or 'platinum').

    Returns:
        Final discounted amount rounded to 2 decimal places.

    Raises:
        ValueError: If amount is negative or tier is not recognized.
    """
    if amount < 0:
        raise ValueError(f"Amount cannot be negative, got {amount}.")

    normalized_tier = tier.strip().lower()
    if normalized_tier not in TIER_DISCOUNTS:
        raise ValueError(
            f"Unsupported loyalty tier: {tier!r}. Expected one of {sorted(TIER_DISCOUNTS)}."
        )

    rate = TIER_DISCOUNTS[normalized_tier]
    return round(amount * (1.0 - rate), 2)
