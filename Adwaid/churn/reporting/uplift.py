class UpliftReport:
    def __init__(
        self,
        treatment_retained: int,
        treatment_total: int,
        control_retained: int,
        control_total: int,
    ) -> None:
        if treatment_total <= 0 or control_total <= 0:
            raise ValueError("treatment_total and control_total must be greater than 0")
        self.treatment_rate = treatment_retained / treatment_total
        self.control_rate = control_retained / control_total
        self.uplift = self.treatment_rate - self.control_rate

    def __str__(self) -> str:
        return (
            f"Treatment: {self.treatment_rate:.2%} | "
            f"Control: {self.control_rate:.2%} | "
            f"Uplift: {self.uplift:+.2%}"
        )


def compute_uplift(
    treatment_retained: int,
    treatment_total: int,
    control_retained: int,
    control_total: int,
) -> UpliftReport:
    return UpliftReport(
        treatment_retained=treatment_retained,
        treatment_total=treatment_total,
        control_retained=control_retained,
        control_total=control_total,
    )


if __name__ == "__main__":
    report = compute_uplift(65, 100, 50, 100)
    print(report)