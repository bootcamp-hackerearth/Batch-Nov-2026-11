from dataclasses import dataclass


@dataclass
class JourneyAssignment:

    campaign_id: str
    customer_id: str
    group: str
    offer_code: str
    entered_at: str
    retained_90d: int = 0
    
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


if __name__ == "__main__":
    sample = JourneyAssignment(
        campaign_id="CMP01",
        customer_id="C001",
        group="treatment",
        offer_code="OFF10",
        entered_at="2026-11-10",
        retained_90d=1,
    )
    print(sample)