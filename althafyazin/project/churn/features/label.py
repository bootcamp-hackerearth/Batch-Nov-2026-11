from datetime import timedelta


def calculate_churn_label(purchase_dates, snapshot_date):
    past_start = snapshot_date - timedelta(days=365)
    future_end = snapshot_date + timedelta(days=90)

    past_purchases = [
        date for date in purchase_dates
        if past_start < date <= snapshot_date
    ]

    future_purchases = [
        date for date in purchase_dates
        if snapshot_date < date <= future_end
    ]

    return bool(past_purchases) and not future_purchases