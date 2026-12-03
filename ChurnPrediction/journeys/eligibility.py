import pandas as pd

def get_eligible_customers(data, threshold=0.60):
    eligible_customers = data[
        (data["churn_probability"] >= threshold) &
        (data["customer_value_band"].isin(["Gold", "Platinum"])) &
        (~data["marketing_opt_out"])
    ].copy()

    return eligible_customers
