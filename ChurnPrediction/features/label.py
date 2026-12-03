from datetime import date, timedelta

def calculate_churn_label(purchase_dates, snapshot_date, data_end_date):
    future_end_date = snapshot_date + timedelta(days=90)
    past_start_date = snapshot_date - timedelta(days=365)

    if data_end_date < future_end_date:
        return None

    previous_purchases = [
        d for d in purchase_dates
        if past_start_date < d <= snapshot_date
    ]

    future_purchases = [
        d for d in purchase_dates
        if snapshot_date < d <= future_end_date
    ]

    if not previous_purchases:
        return None

    return 1 if not future_purchases else 0