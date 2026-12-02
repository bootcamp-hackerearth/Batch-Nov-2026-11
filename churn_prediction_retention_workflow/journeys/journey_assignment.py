
from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class JourneyAssignment:
    campaign_id: str
    customer_id: str
    group: str
    offer_code: Optional[str]
    entered_at: date
    retained_90d: Optional[bool] = None
