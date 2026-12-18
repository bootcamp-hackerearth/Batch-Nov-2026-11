import math


def calculate_uplift(treatment_retained, treatment_total,
                     control_retained, control_total):

    if treatment_total <= 0 or control_total <= 0:
        raise ValueError("Group totals must be positive")

    if not (0 <= treatment_retained <= treatment_total):
        raise ValueError("Invalid treatment retained count")

    if not (0 <= control_retained <= control_total):
        raise ValueError("Invalid control retained count")

    treatment_rate = treatment_retained / treatment_total
    control_rate = control_retained / control_total

    uplift = treatment_rate - control_rate

    pooled_p = (
        treatment_retained + control_retained
    ) / (
        treatment_total + control_total
    )

    se = math.sqrt(
        pooled_p * (1 - pooled_p) *
        (1 / treatment_total + 1 / control_total)
    )

    ci_low = uplift - 1.96 * se
    ci_high = uplift + 1.96 * se

    return {
        "treatment_rate": treatment_rate,
        "control_rate": control_rate,
        "uplift": uplift,
        "pooled_p": pooled_p,
        "se": se,
        "ci_low": ci_low,
        "ci_high": ci_high
    }