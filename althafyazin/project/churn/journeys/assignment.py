
import random

from churn.config import CONTROL_PCT, RANDOM_SEED


class JourneyAssignment:
    def __init__(
        self,
        campaign_id,
        customer_id,
        group,
        offer_code,
        entered_at,
        retained_90d=None
    ):
        self.campaign_id = campaign_id
        self.customer_id = customer_id
        self.group = group
        self.offer_code = offer_code
        self.entered_at = entered_at
        self.retained_90d = retained_90d


def assign_control_group(
    customers,
    campaign_id,
    entered_at,
    control_pct=CONTROL_PCT,
    seed=RANDOM_SEED
):
    if not 10 <= control_pct <= 50:
        raise ValueError("Control percentage must be between 10 and 50")

    shuffled = customers.copy()

    
    rng = random.Random(f"{seed}-{campaign_id}")
    rng.shuffle(shuffled)

    control_count = round(len(shuffled) * control_pct / 100)

    assignments = []

    for index, customer in enumerate(shuffled):
        group = "control" if index < control_count else "treatment"

        offer_code = (
            None if group == "control"
            else customer.get("offer_code")
        )

        assignment = JourneyAssignment(
            campaign_id=campaign_id,
            customer_id=customer["customer_id"],
            group=group,
            offer_code=offer_code,
            entered_at=entered_at
        )

        assignments.append(assignment)

    return assignments
