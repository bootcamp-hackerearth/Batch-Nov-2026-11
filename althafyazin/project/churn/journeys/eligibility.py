
def is_eligible_for_journey(
    score_row,
    customer_row,
    min_probability=0.60
):
    """
    Check whether a customer is eligible for a retention journey.
    """

    return (
        score_row["churn_probability"] >= min_probability
        and customer_row["value_band"] in ("Gold", "Platinum")
        and customer_row["opted_out"] is False
    )
