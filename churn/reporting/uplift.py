"""F-08 Uplift with 95% confidence interval (RET-CP-05)."""

from collections import defaultdict
from dataclasses import dataclass
import math
from typing import Any


@dataclass(frozen=True)
class UpliftResult:
    n_treatment: int
    n_control: int
    treatment_rate: float
    control_rate: float
    uplift: float
    ci_low: float
    ci_high: float


def compute_uplift_ci(assignments: list[Any], z_score: float = 1.96) -> UpliftResult:
    """Compute treatment vs. control retention uplift and 95% CI (F-08).

    Accepts JourneyAssignment-like objects or dicts with 'group' and 'retained_90d'.
    """
    cohorts: defaultdict[str, list[bool]] = defaultdict(list)
    for rec in assignments:
        group = rec["group"] if isinstance(rec, dict) else rec.group
        retained = rec["retained_90d"] if isinstance(rec, dict) else rec.retained_90d
        if retained is None:
            continue
        key = str(group).strip().lower()
        if key in ("treatment", "control"):
            cohorts[key].append(bool(retained))

    treat = cohorts["treatment"]
    ctrl = cohorts["control"]
    n_t = len(treat)
    n_c = len(ctrl)
    if n_t == 0 or n_c == 0:
        raise ValueError("Both treatment and control cohorts must have at least one labeled record.")

    p_t = sum(treat) / n_t
    p_c = sum(ctrl) / n_c
    delta = p_t - p_c
    se = math.sqrt((p_t * (1.0 - p_t)) / n_t + (p_c * (1.0 - p_c)) / n_c)
    margin = z_score * se

    return UpliftResult(
        n_treatment=n_t,
        n_control=n_c,
        treatment_rate=round(p_t, 4),
        control_rate=round(p_c, 4),
        uplift=round(delta, 4),
        ci_low=round(delta - margin, 4),
        ci_high=round(delta + margin, 4),
    )


if __name__ == "__main__":
    sample = (
        [{"group": "treatment", "retained_90d": True}] * 65
        + [{"group": "treatment", "retained_90d": False}] * 35
        + [{"group": "control", "retained_90d": True}] * 50
        + [{"group": "control", "retained_90d": False}] * 50
    )
    print(compute_uplift_ci(sample))
