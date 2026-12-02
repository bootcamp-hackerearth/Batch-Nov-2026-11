from dataclasses import dataclass


@dataclass
class JourneyAssignment:

    campaign_id: str
    customer_id: str
    group: str
    offer_code: str
    entered_at: str
    retained_90d: int = 0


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