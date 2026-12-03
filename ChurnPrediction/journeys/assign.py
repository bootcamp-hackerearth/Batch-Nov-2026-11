from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import random

@dataclass
class JourneyAssignment:
    campaign_id: str
    customer_id: str
    group: str
    offer_code: Optional[str]
    entered_at: datetime
    retained_90d: Optional[int]
    reminder_allowed: bool = False
    retained_90d: Optional[int]

def assign_control_group(
    eligible_customers,
    campaign_id,
    entered_at,
    control_pct=20,
    offer_code="RETENTION_OFFER",
    random_seed=42
):
    if not 10 <= control_pct <= 50:
        raise ValueError("Control percentage must be between 10 and 50")

    customers = eligible_customers.to_dict("records")

    rng = random.Random(random_seed)
    rng.shuffle(customers)

    control_count = round(len(customers) * control_pct / 100)

    assignments = []

    for index, customer in enumerate(customers):
        is_control = index < control_count

        assignment = JourneyAssignment(
            campaign_id=campaign_id,
            customer_id=customer["customer_id"],
            group="control" if is_control else "treatment",
            offer_code=None if is_control else offer_code,
            reminder_allowed=not is_control,
            entered_at=entered_at,
            retained_90d=None
        )

        assignments.append(assignment)

    return assignments
