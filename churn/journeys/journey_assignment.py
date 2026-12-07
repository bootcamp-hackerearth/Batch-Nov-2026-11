"""Data model and cohort helpers for the journey_assignment table (RET-CP-05)."""

from dataclasses import dataclass
from typing import Iterator


@dataclass
class JourneyAssignment:
    campaign_id: str
    customer_id: str
    group: str
    offer_code: str | None
    entered_at: str
    retained_90d: bool | None = None

    def __post_init__(self) -> None:
        self.campaign_id = self.campaign_id.strip().upper()
        self.customer_id = self.customer_id.strip().upper()
        self.group = self.group.strip().lower()
        self.entered_at = self.entered_at.strip()

        if not self.campaign_id or not self.customer_id:
            raise ValueError("campaign_id and customer_id cannot be empty.")
        if self.group not in ("treatment", "control"):
            raise ValueError("group must be 'treatment' or 'control'.")
        if self.group == "control":
            self.offer_code = None
        elif self.offer_code is not None:
            self.offer_code = self.offer_code.strip().upper()


def summarize_campaign_retention(assignments: list[JourneyAssignment]) -> dict[str, float]:
    """Compute 90-day retention rates for treatment vs. control cohorts."""
    treatment = [a for a in assignments if a.group == "treatment" and a.retained_90d is not None]
    control = [a for a in assignments if a.group == "control" and a.retained_90d is not None]

    treat_rate = sum(1 for a in treatment if a.retained_90d) / len(treatment) if treatment else 0.0
    ctrl_rate = sum(1 for a in control if a.retained_90d) / len(control) if control else 0.0

    return {
        "treatment_rate": round(treat_rate, 4),
        "control_rate": round(ctrl_rate, 4),
        "net_lift": round(treat_rate - ctrl_rate, 4),
    }


class CampaignCohort:
    """Iterable container of JourneyAssignment records with dunder support."""

    def __init__(
        self,
        campaign_id: str,
        assignments: list[JourneyAssignment] | None = None,
    ) -> None:
        self.campaign_id = campaign_id.strip().upper()
        self._assignments: list[JourneyAssignment] = list(assignments or [])

    def __len__(self) -> int:
        return len(self._assignments)

    def __iter__(self) -> Iterator[JourneyAssignment]:
        return iter(self._assignments)

    def __str__(self) -> str:
        summary = summarize_campaign_retention(self._assignments)
        return (
            f"CampaignCohort({self.campaign_id}, size={len(self)}, "
            f"net_lift={summary['net_lift']:+.4f})"
        )

    def __repr__(self) -> str:
        return f"CampaignCohort(campaign_id={self.campaign_id!r}, count={len(self)})"


if __name__ == "__main__":
    sample_assignments = [
        JourneyAssignment("camp-01", "cust-101", "treatment", "SAVE20", "2026-09-01", True),
        JourneyAssignment("camp-01", "cust-102", "treatment", "SAVE20", "2026-09-01", True),
        JourneyAssignment("camp-01", "cust-103", "control", "SAVE20", "2026-09-01", False),
        JourneyAssignment("camp-01", "cust-104", "control", None, "2026-09-01", True),
    ]
    for item in sample_assignments:
        print(item)
    print("Retention Summary:", summarize_campaign_retention(sample_assignments))
