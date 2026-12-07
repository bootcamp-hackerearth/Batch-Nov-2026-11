from datetime import timedelta

from churn.config import ACTIVE_DAYS, CHURN_DAYS


def calculate_churn_label(purchase_dates, snapshot_date):
    past_start = snapshot_date - timedelta(days=ACTIVE_DAYS)
    future_end = snapshot_date + timedelta(days=CHURN_DAYS)

    past_purchases = [
        date for date in purchase_dates
        if past_start < date <= snapshot_date
    ]

    future_purchases = [
        date for date in purchase_dates
        if snapshot_date < date <= future_end
    ]

    return bool(past_purchases) and not future_purchases