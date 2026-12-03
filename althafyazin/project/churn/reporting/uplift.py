
from math import sqrt


def calculate_uplift(
    retained_treatment,
    n_t,
    retained_control,
    n_c
):
    if n_t <= 0 or n_c <= 0:
        raise ValueError("Both groups must contain at least one customer")

    if not 0 <= retained_treatment <= n_t:
        raise ValueError("Invalid retained treatment count")

    if not 0 <= retained_control <= n_c:
        raise ValueError("Invalid retained control count")

  
    p_t = retained_treatment / n_t
    p_c = retained_control / n_c


    uplift = p_t - p_c

   
    p = (retained_treatment + retained_control) / (n_t + n_c)


    se = sqrt(p * (1 - p) * (1 / n_t + 1 / n_c))

   
    ci_low = uplift - 1.96 * se
    ci_high = uplift + 1.96 * se

    return {
        "treatment_rate": p_t,
        "control_rate": p_c,
        "uplift": uplift,
        "ci_low": ci_low,
        "ci_high": ci_high
    }
