def is_eligible(churn_probability, customer_value_band):
    return (
        churn_probability >= 0.60
        and customer_value_band in ["Gold", "Platinum"]
    )