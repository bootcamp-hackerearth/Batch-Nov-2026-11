from dataclasses import dataclass
import math


@dataclass
class UpliftResult:
    treatment_rate: float
    control_rate: float
    uplift: float
    ci_low: float
    ci_high: float

    def __str__(self) -> str:
        sign = "+" if self.uplift >= 0 else ""
        return f"Uplift: {sign}{self.uplift * 100:.2f}%"


class UpliftSummary(UpliftResult):
    def __init__(self, result: UpliftResult, sample_size: int) -> None:
        super().__init__(
            treatment_rate=result.treatment_rate,
            control_rate=result.control_rate,
            uplift=result.uplift,
            ci_low=result.ci_low,
            ci_high=result.ci_high,
        )
        self.sample_size = sample_size

    def __repr__(self) -> str:
        return (
            f"UpliftSummary(uplift={self.uplift:.4f}, "
            f"ci=[{self.ci_low:.4f}, {self.ci_high:.4f}], n={self.sample_size})"
        )


def compute_uplift(
    retained_treatment: int,
    n_treatment: int,
    retained_control: int,
    n_control: int,
) -> UpliftResult:
    if n_treatment <= 0 or n_control <= 0:
        raise ValueError("n_treatment and n_control must be positive")

    p_t = retained_treatment / n_treatment
    p_c = retained_control / n_control
    uplift = p_t - p_c

    pooled_p = (retained_treatment + retained_control) / (n_treatment + n_control)
    se = math.sqrt(pooled_p * (1.0 - pooled_p) * ((1.0 / n_treatment) + (1.0 / n_control)))
    ci_low = uplift - (1.96 * se)
    ci_high = uplift + (1.96 * se)

    return UpliftResult(
        treatment_rate=p_t,
        control_rate=p_c,
        uplift=uplift,
        ci_low=ci_low,
        ci_high=ci_high,
    )


if __name__ == "__main__":
    res = compute_uplift(65, 100, 50, 100)
    print("Str:", str(res))
    summary = UpliftSummary(res, sample_size=200)
    print("Repr:", repr(summary))