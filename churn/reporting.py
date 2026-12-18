"""PY-05: Uplift Reporting & Cost Guardrail (F-08, F-09, R-06 | Tests: T-07, T-08)."""

import math

from churn.config import GUARDRAIL_PCT

def calculate_uplift_report(
    retained_treatment: int, n_treatment: int, retained_control: int, n_control: int
) -> dict:
     treatment_rate = retained_treatment / n_treatment
     control_rate = retained_control / n_control
     uplift = treatment_rate - control_rate
     pooled_p = (retained_treatment + retained_control) / (n_treatment + n_control)
     se = math.sqrt(pooled_p * (1 - pooled_p) * (1 / n_treatment + 1 / n_control))
     ci_low = uplift - (1.96 * se)
     ci_high = uplift + (1.96 * se)
     
     return {
        "treatment_rate": treatment_rate,
        "control_rate": control_rate,
        "uplift": uplift,
        "pooled_p": pooled_p,
        "se": se,
        "ci_low": ci_low,
        "ci_high": ci_high,
    }


def compute_expected_value_saved(treated_customers: list[dict]) -> float:
   
   
    return float(
        sum(
            row["churn_probability"] * row["monetary_365d"]
            for row in treated_customers
        )
    )


def evaluate_cost_guardrail(offer_cost: float, expected_value_saved: float) -> dict:
    max_allowed_cost = expected_value_saved * GUARDRAIL_PCT
    guardrail_ok = bool(offer_cost <= max_allowed_cost)
    return {
        "offer_cost": offer_cost,
        "value_saved": expected_value_saved,
        "max_allowed_cost": max_allowed_cost,
        "guardrail_ok": guardrail_ok,
    }
