import math
from typing import Any

def calculate_uplift(
    data_or_treatment: Any,
    n_t: int | None = None,
    retained_control: int | None = None,
    n_c: int | None = None,
) -> dict[str, float | None]:

    # DataFrame input
    if hasattr(data_or_treatment, "columns"):
        data = data_or_treatment

        treatment = data[
            (data["group"].str.lower() == "treatment")
            & data["retained_90d"].notna()
        ]["retained_90d"]

        control = data[
            (data["group"].str.lower() == "control")
            & data["retained_90d"].notna()
        ]["retained_90d"]

        p_t = float(treatment.mean()) if not treatment.empty else 0.0
        p_c = float(control.mean()) if not control.empty else 0.0

        if treatment.empty or control.empty:
            return {
                "treatment_retention": p_t,
                "control_retention": p_c,
                "uplift": p_t - p_c,
                "ci_low": None,
                "ci_high": None,
            }

        retained_treatment = int(treatment.sum())
        retained_control = int(control.sum())
        n_t = len(treatment)
        n_c = len(control)

    else:
        retained_treatment = data_or_treatment

        if n_t is None or retained_control is None or n_c is None:
            raise ValueError("All group counts must be provided")

    if n_t <= 0 or n_c <= 0:
        raise ValueError("Group sizes must be greater than zero")

    if not 0 <= retained_treatment <= n_t:
        raise ValueError("Invalid treatment retention count")

    if not 0 <= retained_control <= n_c:
        raise ValueError("Invalid control retention count")

    p_t = retained_treatment / n_t
    p_c = retained_control / n_c

    uplift = p_t - p_c

    # Unpooled standard error for difference in proportions
    standard_error = math.sqrt(
        (p_t * (1 - p_t) / n_t)
        + (p_c * (1 - p_c) / n_c)
    )

    margin = 1.96 * standard_error

    return {
        "treatment_retention": p_t,
        "control_retention": p_c,
        "uplift": uplift,
        "ci_low": max(-1.0, uplift - margin),
        "ci_high": min(1.0, uplift + margin),
    }


def generate_uplift_report(assignments: Any) -> dict[str, float | None]:
    """Generate uplift report from customer assignments."""

    if hasattr(assignments, "to_dict"):
        assignments = assignments.to_dict("records")

    completed = [
        a for a in assignments
        if (
            a.get("retained_90d")
            if isinstance(a, dict)
            else a.retained_90d
        ) is not None
    ]

    treatment = [
        a for a in completed
        if (
            a.get("group")
            if isinstance(a, dict)
            else a.group
        ).lower() == "treatment"
    ]

    control = [
        a for a in completed
        if (
            a.get("group")
            if isinstance(a, dict)
            else a.group
        ).lower() == "control"
    ]

    if not treatment or not control:
        raise ValueError(
            "Both treatment and control groups must have customers"
        )

    retained_treatment = sum(
        a.get("retained_90d") if isinstance(a, dict) else a.retained_90d
        for a in treatment
    )

    retained_control = sum(
        a.get("retained_90d") if isinstance(a, dict) else a.retained_90d
        for a in control
    )

    return calculate_uplift(
        retained_treatment,
        len(treatment),
        retained_control,
        len(control),
    )
