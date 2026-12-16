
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
    control_pct: int = 20,
    min_probability: float = SCORE_THRESHOLD,
    bands: Optional[list] = None,
    seed: int = RANDOM_SEED,
) -> pd.DataFrame:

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

    if type(control_pct) is not int or not 10 <= control_pct <= 50:
        raise ValueError("control_pct must be an integer between 10 and 50.")

    if (
        isinstance(min_probability, bool)
        or not isinstance(min_probability, (int, float))
        or not 0 <= min_probability <= 1
    ):
        raise ValueError("min_probability must be between 0 and 1.")

    if bands is None:
        bands = list(ELIGIBLE_VALUE_BANDS)

    if (
        not isinstance(bands, list)
        or not bands
        or not all(isinstance(band, str) for band in bands)
    ):
        raise ValueError("bands must be a non-empty list of strings.")

    if type(seed) is not int:
        raise ValueError("seed must be an integer.")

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
        (merged["churn_probability"] >= min_probability)
        & (merged["customer_value_band"].isin(bands))
        & (merged["marketing_consent"] == True)
    ].copy()

    if eligible.empty:
        return pd.DataFrame(columns=output_columns)

    rng = np.random.default_rng(seed)
    shuffled_positions = rng.permutation(len(eligible))

    control_count = round(len(eligible) * control_pct / 100)

    eligible = eligible.reset_index(drop=True)
    eligible["group"] = "treatment"

    control_positions = shuffled_positions[:control_count]
    eligible.loc[control_positions, "group"] = "control"

    eligible["offer_code"] = None

    treatment_mask = eligible["group"] == "treatment"

    eligible.loc[treatment_mask, "offer_code"] = (
        eligible.loc[treatment_mask, "reason_1"].apply(select_offer)
    )

    eligible["campaign_id"] = campaign_id
    eligible["entered_at"] = entered_at
    eligible["retained_90d"] = None

    return eligible[output_columns].reset_index(drop=True)
