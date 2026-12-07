import pandas as pd
from config import GUARDRAIL_PCT

class OfferGuardrailError(Exception):
    """Raised when an offer violates the business cost guardrail."""

def check_offer_guardrail(data: pd.DataFrame) -> pd.DataFrame:
    """Check whether each offer cost stays within the allowed limit."""

    required_columns = [
        "risk_score",
        "twelve_month_spend",
        "offer_cost",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise OfferGuardrailError(
            f"Missing required columns: {missing_columns}"
        )

    result = data.copy()

    result["expected_value_saved"] = (
        result["risk_score"] * result["twelve_month_spend"]
    )

    result["max_allowed_offer_cost"] = (
        result["expected_value_saved"] * GUARDRAIL_PCT / 100
    )

    result["offer_approved"] = (
        result["offer_cost"] <= result["max_allowed_offer_cost"]
    )

    return result