
from datetime import timedelta

import numpy as np
import pandas as pd


CONFIDENCE_Z = 1.96
OBSERVATION_DAYS = 90


def measure_90_day_retention(
    assignments: pd.DataFrame,
    transactions: pd.DataFrame,
    data_through=None,
) -> pd.DataFrame:
    """
    Measure whether each assigned customer made at least one
    purchase during the 90 days after entering a journey.

    The observation window is:
        entered_at < transaction_date <= entered_at + 90 days

    Incomplete observation windows are rejected.
    """

    required_assignment_columns = {
        "campaign_id",
        "customer_id",
        "group",
        "entered_at",
    }

    required_transaction_columns = {
        "customer_id",
        "transaction_date",
    }

    if not required_assignment_columns.issubset(assignments.columns):
        raise ValueError("Missing required journey assignment columns.")

    if not required_transaction_columns.issubset(transactions.columns):
        raise ValueError("Missing required transaction columns.")

    result = assignments.copy()

    if result.empty:
        result["retained_90d"] = pd.Series(dtype="bool")
        return result

    if result.duplicated(["campaign_id", "customer_id"]).any():
        raise ValueError("Duplicate customer assignments found in a campaign.")

    if not result["group"].isin(["treatment", "control"]).all():
        raise ValueError("Group must be treatment or control.")

    result["entered_at"] = pd.to_datetime(
        result["entered_at"], errors="raise"
    ).dt.normalize()

    transaction_data = transactions[
        ["customer_id", "transaction_date"]
    ].copy()

    transaction_data["transaction_date"] = pd.to_datetime(
        transaction_data["transaction_date"], errors="raise"
    ).dt.normalize()

    if transaction_data["transaction_date"].isna().any():
        raise ValueError("Transaction dates cannot be missing.")

    if data_through is None:
        if transaction_data.empty:
            raise ValueError("Cannot determine transaction data coverage.")
        data_through = transaction_data["transaction_date"].max()
    else:
        data_through = pd.Timestamp(data_through).normalize()

    observation_end = (
        result["entered_at"] + pd.Timedelta(days=OBSERVATION_DAYS)
    )

    if (observation_end > data_through).any():
        raise ValueError(
            "Some customers do not have a complete 90-day "
            "observation period. Wait for more transaction data."
        )

    # Match each journey assignment with that customer's transactions.
    matched = result[
        ["campaign_id", "customer_id", "entered_at"]
    ].merge(
        transaction_data,
        on="customer_id",
        how="left",
    )

    # Count purchases strictly after entry and up to day 90.
    valid_purchases = matched[
        (matched["transaction_date"] > matched["entered_at"])
        & (
            matched["transaction_date"]
            <= matched["entered_at"] + pd.Timedelta(days=90)
        )
    ]

    retained_customers = valid_purchases[
        ["campaign_id", "customer_id"]
    ].drop_duplicates()

    retained_customers["retained_90d"] = True

    result = result.merge(
        retained_customers,
        on=["campaign_id", "customer_id"],
        how="left",
        validate="one_to_one",
    )

    result["retained_90d"] = (
        result["retained_90d"].fillna(False).astype(bool)
    )

    return result


def calculate_uplift(assignments: pd.DataFrame) -> dict:
    """
    Calculate treatment and control retention rates,
    uplift, and the 95% confidence interval using
    the pooled two-proportion z-test.
    """

    required_columns = {"group", "retained_90d"}

    if not required_columns.issubset(assignments.columns):
        raise ValueError("Missing group or retention columns.")

    if assignments.empty:
        raise ValueError("No journey assignments available.")

    if assignments["retained_90d"].isna().any():
        raise ValueError("Retention outcomes are incomplete.")

    if not assignments["group"].isin(["treatment", "control"]).all():
        raise ValueError("Invalid journey group.")

    treatment = assignments[
        assignments["group"] == "treatment"
    ]

    control = assignments[
        assignments["group"] == "control"
    ]

    n_t = len(treatment)
    n_c = len(control)

    if n_t == 0 or n_c == 0:
        raise ValueError(
            "Both treatment and control groups must contain customers."
        )

    retained_t = int(treatment["retained_90d"].sum())
    retained_c = int(control["retained_90d"].sum())

    treatment_rate = retained_t / n_t
    control_rate = retained_c / n_c

    uplift = treatment_rate - control_rate

    # Pooled proportion for the two-proportion z-test.
    pooled_rate = (retained_t + retained_c) / (n_t + n_c)

    standard_error = np.sqrt(
        pooled_rate
        * (1 - pooled_rate)
        * (1 / n_t + 1 / n_c)
    )

    margin_of_error = CONFIDENCE_Z * standard_error

    ci_low = uplift - margin_of_error
    ci_high = uplift + margin_of_error

    return {
        "treatment_customers": n_t,
        "treatment_retained": retained_t,
        "treatment_retention_rate": treatment_rate,
        "control_customers": n_c,
        "control_retained": retained_c,
        "control_retention_rate": control_rate,
        "uplift": uplift,
        "standard_error": standard_error,
        "ci_low": ci_low,
        "ci_high": ci_high,
        "confidence_level": 0.95,
    }


def print_uplift_report(report: dict) -> None:
    """Display the uplift report in a readable format."""

    print("\n========== UPLIFT ANALYSIS REPORT ==========")

    print(
        f"Treatment retention: "
        f"{report['treatment_retention_rate']:.2%}"
    )

    print(
        f"Control retention:   "
        f"{report['control_retention_rate']:.2%}"
    )

    print(f"Uplift:               {report['uplift']:.2%}")

    print(
        f"95% Confidence Interval: "
        f"[{report['ci_low']:.4f}, {report['ci_high']:.4f}]"
    )

    print(f"Standard Error:       {report['standard_error']:.4f}")

    print("============================================")


def validate_t07() -> None:
    """Validate the implementation against TDD acceptance test T-07."""

    sample = pd.DataFrame({
        "group": ["treatment"] * 1000 + ["control"] * 1000,
        "retained_90d": (
            [True] * 180
            + [False] * 820
            + [True] * 150
            + [False] * 850
        ),
    })

    report = calculate_uplift(sample)

    assert np.isclose(report["treatment_retention_rate"], 0.18)
    assert np.isclose(report["control_retention_rate"], 0.15)
    assert np.isclose(report["uplift"], 0.03)
    assert np.isclose(report["ci_low"], -0.0025, atol=0.001)
    assert np.isclose(report["ci_high"], 0.0625, atol=0.001)

    print("\nT-07 validation: PASSED")
    print_uplift_report(report)


if __name__ == "__main__":
    validate_t07()
