from dataclasses import dataclass
import random


@dataclass
class JourneyAssignment:
    campaign_id: str
    customer_id: str
    group: str
    offer_code: str | None
    entered_at: str
    retained_90d: bool | None = None

    def __post_init__(self):
        if self.group not in ("treatment", "control"):
            raise ValueError("group must be 'treatment' or 'control'")
        if self.group == "control":
            self.offer_code = None

    def __repr__(self) -> str:
        return (
            f"JourneyAssignment(campaign_id={self.campaign_id!r}, "
            f"customer_id={self.customer_id!r}, group={self.group!r}, offer_code={self.offer_code!r})"
        )


def create_assignment(
    campaign_id: str,
    customer_id: str,
    group: str,
    offer_code: str | None,
    entered_at: str,
    retained_90d: bool | None = None,
) -> JourneyAssignment:
    return JourneyAssignment(
        campaign_id=campaign_id,
        customer_id=customer_id,
        group=group,
        offer_code=offer_code,
        entered_at=entered_at,
        retained_90d=retained_90d,
    )


def summarize_groups(assignments: list[dict]) -> dict:
    treatment_count = sum(1 for row in assignments if row.get("group") == "treatment")
    control_count = sum(1 for row in assignments if row.get("group") == "control")
    return {
        "total": len(assignments),
        "treatment": treatment_count,
        "control": control_count,
    }


def assign_group(customers: list[dict], control_pct: float = 0.20, seed: int = 42) -> list[dict]:
    if not (0.10 <= control_pct <= 0.50):
        raise ValueError("control_pct must be between 0.10 and 0.50")

    eligible = [dict(c) for c in customers if not c.get("opted_out", False)]
    rng = random.Random(seed)
    indices = list(range(len(eligible)))
    rng.shuffle(indices)

    control_count = int(round(len(eligible) * control_pct))
    control_indices = set(indices[:control_count])

    output = []
    for idx, row in enumerate(eligible):
        if idx in control_indices:
            row["group"] = "control"
            row["offer_code"] = None
        else:
            row["group"] = "treatment"
        output.append(row)

    return output