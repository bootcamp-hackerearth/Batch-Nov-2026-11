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
     ci_low = uplift - 1.96 * se
     ci_high = uplift + 1.96 * se
    # TODO (PY-05):
    # 1. Validate `n_treatment > 0` and `n_control > 0`.
    # 2. Compute `treatment_rate`, `control_rate`, `uplift = treatment_rate - control_rate`.
    # 3. Compute `pooled_p`, `se = math.sqrt(pooled_p * (1 - pooled_p) * (1 / n_treatment + 1 / n_control))`.
    # 4. Compute 95% CI: `uplift +/- 1.96 * se` (`ci_low`, `ci_high`).
    return {
        "treatment_rate": 0.0,
        "control_rate": 0.0,
        "uplift": 0.0,
        "pooled_p": 0.0,
        "se": 0.0,
        "ci_low": 0.0,
        "ci_high": 0.0,
    }


def compute_expected_value_saved(treated_customers: list[dict]) -> float:
    """Compute total expected monetary value saved across treated customers (F-09).

    Inputs:
        treated_customers: List of dicts each containing `churn_probability` (float)
            and `monetary_365d` (float).

    Returns:
        Total expected value saved (float).
    """
    # TODO (PY-05):
    # 1. Sum `c["churn_probability"] * c["monetary_365d"]` over `treated_customers`.
    return 0.0


def evaluate_cost_guardrail(offer_cost: float, expected_value_saved: float) -> dict:
    """Check whether `offer_cost` stays within `GUARDRAIL_PCT` (8%) of `expected_value_saved` (R-06, T-08).

    Inputs:
        offer_cost: Total campaign offer cost (float).
        expected_value_saved: Total expected value saved (float).

    Returns:
        Dict with keys: `offer_cost` (float), `value_saved` (float),
        `max_allowed_cost` (float), `guardrail_ok` (bool).
    """
    # TODO (PY-05):
    # 1. Compute `max_allowed_cost = round(GUARDRAIL_PCT * expected_value_saved, 2)`.
    # 2. Set `guardrail_ok = offer_cost <= max_allowed_cost`.
    return {
        "offer_cost": offer_cost,
        "value_saved": expected_value_saved,
        "max_allowed_cost": 0.0,
        "guardrail_ok": True,
    }
