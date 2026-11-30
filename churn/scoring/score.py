"""Data model for the score table (RET-CP-05)."""

from dataclasses import dataclass


@dataclass
class Score:
    customer_id: str
    score_date: str
    churn_probability: float
    reason_1: str
    reason_2: str
    reason_3: str
    model_version: str

    def __post_init__(self) -> None:
        self.customer_id = self.customer_id.strip().upper()
        self.score_date = self.score_date.strip()
        self.reason_1 = self.reason_1.strip()
        self.reason_2 = self.reason_2.strip()
        self.reason_3 = self.reason_3.strip()
        self.model_version = self.model_version.strip()

        if not self.customer_id:
            raise ValueError("customer_id cannot be empty.")
        if not (0.0 <= self.churn_probability <= 1.0):
            raise ValueError("churn_probability must be between 0.0 and 1.0.")

    def format_alert(self) -> str:
        reasons = ", ".join(r for r in (self.reason_1, self.reason_2, self.reason_3) if r)
        return (
            f"[{self.score_date}] {self.customer_id} -> "
            f"Risk: {self.churn_probability:.1%} ({self.model_version}) | Drivers: {reasons}"
        )


if __name__ == "__main__":
    sample_score = Score(
        customer_id=" cust-1042 ",
        score_date="2026-12-01",
        churn_probability=0.824,
        reason_1="  High recency (68 days since last order) ",
        reason_2="Low email open rate (12%)  ",
        reason_3="Drop in 30d app sessions",
        model_version="v1.0.0",
    )
    print(sample_score)
    print(sample_score.format_alert())
