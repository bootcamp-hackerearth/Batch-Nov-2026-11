
from dataclasses import dataclass
from datetime import date
from typing import Optional

import numpy as np
import pandas as pd

SCORE_THRESHOLD = 0.60
ELIGIBLE_VALUE_BANDS = {"Gold", "Platinum"}
CONTROL_PCT = 0.20
RANDOM_SEED = 42


@dataclass
class JourneyAssignment:
    campaign_id: str
    customer_id: str
    group: str
    offer_code: Optional[str]
    entered_at: date
    retained_90d: Optional[bool] = None


def select_offer(reason: str) -> str:
    """Select an offer based on the customer's top churn reason."""

    reason = str(reason).lower()

    if "discount" in reason or "price" in reason:
        return "DISCOUNT_OFFER"

    if "categor" in reason:
        return "CATEGORY_RECOMMENDATION"

    return "PURCHASE_REMINDER"


def assign_journeys(
    scores: pd.DataFrame,
    customers: pd.DataFrame,
    campaign_id: str,
    entered_at: date,
) -> pd.DataFrame:
    """Identify eligible customers and assign treatment/control groups."""

    required_score_columns = {
        "customer_id",
        "churn_probability",
        "reason_1",
    }

    required_customer_columns = {
        "customer_id",
        "customer_value_band",
        "marketing_consent",
    }

    output_columns = [
        "campaign_id",
        "customer_id",
        "group",
        "offer_code",
        "entered_at",
        "retained_90d",
    ]

    if not required_score_columns.issubset(scores.columns):
        raise ValueError("Missing required columns in customer scores.")

    if not required_customer_columns.issubset(customers.columns):
        raise ValueError("Missing required columns in customer data.")

    if scores["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer IDs found in scores.")

    if customers["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer IDs found in customers.")

    if not scores["churn_probability"].between(0, 1).all():
        raise ValueError("Churn probabilities must be between 0 and 1.")

    merged = scores.merge(
        customers[list(required_customer_columns)],
        on="customer_id",
        how="inner",
        validate="one_to_one",
    )

    eligible = merged[
        (merged["churn_probability"] >= SCORE_THRESHOLD)
        & (merged["customer_value_band"].isin(ELIGIBLE_VALUE_BANDS))
        & (merged["marketing_consent"] == True)
    ].copy()

    if eligible.empty:
        return pd.DataFrame(columns=output_columns)

    # Reproducible random assignment using the configured seed.
    rng = np.random.default_rng(RANDOM_SEED)

    shuffled_positions = rng.permutation(len(eligible))

    control_count = round(len(eligible) * CONTROL_PCT)

    eligible = eligible.reset_index(drop=True)
    eligible["group"] = "treatment"

    control_positions = shuffled_positions[:control_count]

    eligible.loc[control_positions, "group"] = "control"

    # Select offers only for treatment customers.
    eligible["offer_code"] = None

    treatment_mask = eligible["group"] == "treatment"

    eligible.loc[treatment_mask, "offer_code"] = (
        eligible.loc[treatment_mask, "reason_1"]
        .apply(select_offer)
    )

    eligible["campaign_id"] = campaign_id
    eligible["entered_at"] = entered_at
    eligible["retained_90d"] = None

    return eligible[output_columns].reset_index(drop=True)