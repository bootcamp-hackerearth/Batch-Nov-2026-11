
from math import sqrt


def calculate_uplift(
    retained_treatment: int,
    total_treatment: int,
    retained_control: int,
    total_control: int
):
    
    # Validate the input values
    if total_treatment <= 0 or total_control <= 0:
        raise ValueError("Group totals must be greater than zero.")

    if not (0 <= retained_treatment <= total_treatment):
        raise ValueError("Invalid treatment retention count.")

    if not (0 <= retained_control <= total_control):
        raise ValueError("Invalid control retention count.")

    # Calculate retention rates
    treatment_rate = retained_treatment / total_treatment
    control_rate = retained_control / total_control

    # Calculate uplift
    uplift = treatment_rate - control_rate

    # Calculate pooled retention rate
    pooled_rate = (
        retained_treatment + retained_control
    ) / (total_treatment + total_control)

    # Calculate pooled standard error
    standard_error = sqrt(
        pooled_rate * (1 - pooled_rate) *
        (1 / total_treatment + 1 / total_control)
    )

    # Calculate 95% confidence interval
    margin_of_error = 1.96 * standard_error

    lower_bound = uplift - margin_of_error
    upper_bound = uplift + margin_of_error

    # Calculate z-test statistic
    z_statistic = uplift / standard_error if standard_error > 0 else 0

    return {
        "treatment_retention_rate": treatment_rate,
        "control_retention_rate": control_rate,
        "uplift": uplift,
        "pooled_rate": pooled_rate,
        "standard_error": standard_error,
        "z_statistic": z_statistic,
        "confidence_interval_95": (lower_bound, upper_bound)
    }
