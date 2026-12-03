import math

def calculate_uplift(
    retained_treatment,
    n_t,
    retained_control,
    n_c
):
    if n_t <= 0 or n_c <= 0:
        raise ValueError("Group sizes must be greater than zero")

    if not 0 <= retained_treatment <= n_t:
        raise ValueError("Invalid treatment retention count")

    if not 0 <= retained_control <= n_c:
        raise ValueError("Invalid control retention count")

    p_t = retained_treatment / n_t
    p_c = retained_control / n_c

    uplift = p_t - p_c

    p = (
        retained_treatment + retained_control
    ) / (n_t + n_c)

    se = math.sqrt(
        p * (1 - p) * (1 / n_t + 1 / n_c)
    )

    ci_low = uplift - (1.96 * se)
    ci_high = uplift + (1.96 * se)

    return {
        "treatment_rate": p_t,
        "control_rate": p_c,
        "uplift": uplift,
        "ci_low": ci_low,
        "ci_high": ci_high
    }

def generate_uplift_report(assignments):
    completed = [
        assignment for assignment in assignments
        if assignment.retained_90d is not None
    ]

    treatment = [
        a for a in completed if a.group == "treatment"
    ]

    control = [
        a for a in completed if a.group == "control"
    ]

    if not treatment or not control:
        raise ValueError(
            "Both treatment and control groups must have customers"
        )

    retained_treatment = sum(
        a.retained_90d for a in treatment
    )

    retained_control = sum(
        a.retained_90d for a in control
    )

    return calculate_uplift(
        retained_treatment=retained_treatment,
        n_t=len(treatment),
        retained_control=retained_control,
        n_c=len(control)
    )