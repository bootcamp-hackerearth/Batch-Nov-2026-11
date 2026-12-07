from dataclasses import dataclass
from datetime import date
from typing import Optional
import pandas as pd
from config import CONTROL_PCT, RANDOM_SEED

@dataclass
class JourneyAssignment:
    """Store a customer's retention journey assignment."""

    customer_id: str
    group: str
    offer_code: Optional[str]
    entered_at: date
    retained_90d: Optional[int]


def assign_customer_groups(data: pd.DataFrame) -> pd.DataFrame:
    """Assign eligible customers to treatment and control groups."""

    result = data.copy()
    result["group"] = "Not Eligible"
    eligible_indices = result.index[
        result["journey_eligible"]
    ]

    eligible_count = len(eligible_indices)

    if eligible_count >= 2 and CONTROL_PCT > 0:
        control_count = round(
            eligible_count * CONTROL_PCT / 100
        )

        control_count = max(1, control_count)
        control_count = min(control_count, eligible_count - 1)

        control_indices = result.loc[
            eligible_indices
        ].sample(
            n=control_count,
            random_state=RANDOM_SEED
        ).index

        result.loc[eligible_indices, "group"] = "Treatment"
        result.loc[control_indices, "group"] = "Control"

    elif eligible_count == 1:
        result.loc[eligible_indices, "group"] = "Treatment"

    return result
