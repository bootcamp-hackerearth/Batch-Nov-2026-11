
from dataclasses import dataclass
from datetime import date
from typing import Optional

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
    """Filter eligible customers and assign treatment/control groups."""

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

    if not required_score_columns.issubset(scores.columns):
        raise ValueError("Missing required columns in customer scores.")

    if not required_customer_columns.issubset(customers.columns):
        raise ValueError("Missing required columns in customer data.")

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
        return pd.DataFrame(
            columns=[
                "campaign_id",
                "customer_id",
                "group",
                "offer_code",
                "entered_at",
                "retained_90d",
            ]
        )

    rng = __import__("numpy").random.default_rng(RANDOM_SEED)

    eligible = eligible.sample(
        frac=1,
        random_state=RANDOM_SEED,
    ).reset_index(drop=True)

    control_count = round(len(eligible) * CONTROL_PCT)

    eligible["group"] = "treatment"
    eligible.loc[:control_count - 1, "group"] = "control"

    eligible["offer_code"] = eligible["reason_1"].apply(select_offer)

    eligible.loc[
        eligible["group"] == "control",
        "offer_code",
    ] = None

    eligible["campaign_id"] = campaign_id
    eligible["entered_at"] = entered_at
    eligible["retained_90d"] = None

    return eligible[
        [
            "campaign_id",
            "customer_id",
            "group",
            "offer_code",
            "entered_at",
            "retained_90d",
        ]
    ]
