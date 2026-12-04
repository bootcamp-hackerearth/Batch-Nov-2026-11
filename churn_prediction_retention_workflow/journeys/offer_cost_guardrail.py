import numpy as np
import pandas as pd


GUARDRAIL_PCT = 0.08
LOOKBACK_DAYS = 365


def prepare_treated_customers(assignments, scores, transactions):
    """Calculate 12-month spend for each treated customer."""

    required_assignments = {
        "campaign_id", "customer_id", "group", "entered_at"
    }
    required_scores = {"customer_id", "churn_probability"}
    required_transactions = {
        "customer_id", "transaction_date", "amount"
    }

    if not required_assignments.issubset(assignments.columns):
        raise ValueError("Assignments are missing required columns.")

    if not required_scores.issubset(scores.columns):
        raise ValueError("Scores are missing required columns.")

    if not required_transactions.issubset(transactions.columns):
        raise ValueError("Transactions are missing required columns.")

    if scores["customer_id"].duplicated().any():
        raise ValueError("Scores contain duplicate customer IDs.")

    treated = assignments[
        assignments["group"].str.lower() == "treatment"
    ].copy()

    if treated.empty:
        return pd.DataFrame(
            columns=[
                "campaign_id",
                "customer_id",
                "churn_probability",
                "customer_12_month_spend",
            ]
        )

    treated["entered_at"] = pd.to_datetime(
        treated["entered_at"], errors="coerce"
    )

    if treated["entered_at"].isna().any():
        raise ValueError("Invalid journey entry dates found.")

    if treated.duplicated(["campaign_id", "customer_id"]).any():
        raise ValueError("Duplicate customer assignment within a campaign.")

    treated = treated.merge(
        scores[["customer_id", "churn_probability"]],
        on="customer_id",
        how="left",
        validate="many_to_one",
    )

    if treated["churn_probability"].isna().any():
        raise ValueError("Missing churn probabilities for treated customers.")

    if not treated["churn_probability"].between(0, 1).all():
        raise ValueError("Churn probabilities must be between 0 and 1.")

    transaction_data = transactions[
        ["customer_id", "transaction_date", "amount"]
    ].copy()

    transaction_data["transaction_date"] = pd.to_datetime(
        transaction_data["transaction_date"], errors="coerce"
    )
    transaction_data["amount"] = pd.to_numeric(
        transaction_data["amount"], errors="coerce"
    )

    if transaction_data["transaction_date"].isna().any():
        raise ValueError("Invalid transaction dates found.")

    if transaction_data["amount"].isna().any():
        raise ValueError("Invalid transaction amounts found.")

    if (transaction_data["amount"] < 0).any():
        raise ValueError("Transaction amounts cannot be negative.")

    # Match each treated customer with their transactions.
    matched = treated[
        ["campaign_id", "customer_id", "entered_at"]
    ].merge(
        transaction_data,
        on="customer_id",
        how="left",
    )

    # Use only transactions in the 365 days before or on entry date.
    valid_transactions = matched[
        (matched["transaction_date"] <= matched["entered_at"])
        & (
            matched["transaction_date"]
            > matched["entered_at"] - pd.Timedelta(days=LOOKBACK_DAYS)
        )
    ]

    spend = (
        valid_transactions.groupby(
            ["campaign_id", "customer_id"]
        )["amount"]
        .sum()
        .rename("customer_12_month_spend")
        .reset_index()
    )

    treated = treated.merge(
        spend,
        on=["campaign_id", "customer_id"],
        how="left",
        validate="one_to_one",
    )

    treated["customer_12_month_spend"] = (
        treated["customer_12_month_spend"].fillna(0)
    )

    return treated[
        [
            "campaign_id",
            "customer_id",
            "churn_probability",
            "customer_12_month_spend",
        ]
    ]


def evaluate_offer_cost_guardrail(treated_customers, total_offer_cost):
    """Evaluate the 8% campaign offer-cost limit."""

    required_columns = {
        "customer_id",
        "churn_probability",
        "customer_12_month_spend",
    }

    if not required_columns.issubset(treated_customers.columns):
        raise ValueError("Treated customer data is missing required columns.")

    if treated_customers["customer_id"].duplicated().any():
        raise ValueError("Duplicate treated customer IDs found.")

    probabilities = pd.to_numeric(
        treated_customers["churn_probability"], errors="coerce"
    )
    spending = pd.to_numeric(
        treated_customers["customer_12_month_spend"], errors="coerce"
    )

    if probabilities.isna().any() or not probabilities.between(0, 1).all():
        raise ValueError("Churn probabilities must be between 0 and 1.")

    if spending.isna().any() or not np.isfinite(spending).all():
        raise ValueError("Customer spending must contain valid numbers.")

    if (spending < 0).any():
        raise ValueError("Customer spending cannot be negative.")

    if not np.isfinite(total_offer_cost) or total_offer_cost < 0:
        raise ValueError("Total offer cost must be a non-negative number.")

    expected_value_saved = float((probabilities * spending).sum())
    max_allowed_offer_cost = expected_value_saved * GUARDRAIL_PCT

    guardrail_ok = total_offer_cost <= max_allowed_offer_cost

    cost_ratio = (
        total_offer_cost / expected_value_saved
        if expected_value_saved > 0
        else (0.0 if total_offer_cost == 0 else float("inf"))
    )

    return {
        "total_offer_cost": float(total_offer_cost),
        "expected_value_saved": expected_value_saved,
        "guardrail_percentage": GUARDRAIL_PCT * 100,
        "max_allowed_offer_cost": max_allowed_offer_cost,
        "cost_percentage": cost_ratio * 100,
        "guardrail_ok": bool(guardrail_ok),
    }


def validate_t08():
    """T-08: $9,000 cost must fail against an $8,000 limit."""

    sample_treated_customers = pd.DataFrame({
        "customer_id": ["CUST001"],
        "churn_probability": [0.50],
        "customer_12_month_spend": [200000.00],
    })

    report = evaluate_offer_cost_guardrail(
        sample_treated_customers,
        total_offer_cost=9000,
    )

    assert report["expected_value_saved"] == 100000.00
    assert report["max_allowed_offer_cost"] == 8000.00
    assert report["guardrail_ok"] is False

    print("T-08 Offer Cost Guardrail Test: PASSED")
    print(f"Offer cost: ${report['total_offer_cost']:,.2f}")
    print(f"Expected value saved: ${report['expected_value_saved']:,.2f}")
    print(f"Maximum allowed cost: ${report['max_allowed_offer_cost']:,.2f}")
    print(f"Guardrail status: {report['guardrail_ok']}")


if __name__ == "__main__":
    validate_t08()
