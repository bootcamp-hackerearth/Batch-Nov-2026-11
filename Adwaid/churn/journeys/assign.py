from dataclasses import dataclass
import random
from Adwaid.churn.config import CONTROL_PCT, RANDOM_SEED


@dataclass
class JourneyAssignment:
    campaign_id: str
    customer_id: str
    group: str
    offer_code: str | None
    assigned_date: str

    def __post_init__(self) -> None:
        if self.group == "control":
            self.offer_code = None


def assign_group(
    customers: list[dict],
    control_pct: float = CONTROL_PCT,
    seed: int = RANDOM_SEED,
) -> list[dict]:
    if not (0.10 <= control_pct <= 0.50):
        raise ValueError("control_pct must be between 0.10 and 0.50")

    rng = random.Random(seed)
    eligible = [c for c in customers if not c.get("opted_out", False)]
    assignments: list[dict] = []

    for cust in eligible:
        group = "control" if rng.random() < control_pct else "treatment"
        offer_code = None if group == "control" else cust.get("offer_code")
        assignments.append(
            {
                "customer_id": cust["customer_id"],
                "group": group,
                "offer_code": offer_code,
            }
        )
    return assignments


def summarize_groups(assignments: list[dict]) -> dict:
    treatment_count = sum(1 for item in assignments if item.get("group") == "treatment")
    control_count = sum(1 for item in assignments if item.get("group") == "control")
    return {
        "total": len(assignments),
        "treatment": treatment_count,
        "control": control_count,
    }


if __name__ == "__main__":
    sample_customers = [
        {"customer_id": "C001", "offer_code": "REMINDER_OFFER", "opted_out": False},
        {"customer_id": "C002", "offer_code": "REMINDER_OFFER", "opted_out": True},
        {"customer_id": "C003", "offer_code": "REMINDER_OFFER", "opted_out": False},
        {"customer_id": "C004", "offer_code": "REMINDER_OFFER", "opted_out": False},
    ]
    assigned = assign_group(sample_customers, control_pct=0.25, seed=42)
    print("Assigned:", assigned)
    print("Summary:", summarize_groups(assigned))