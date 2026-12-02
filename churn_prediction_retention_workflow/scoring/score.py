
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
class Score:
    customer_id: str
    score_date: date
    churn_probability: Decimal
    reason_1: str
    reason_2: str
    reason_3: str
    model_version: str
