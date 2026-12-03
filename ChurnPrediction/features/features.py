from dataclasses import dataclass
from datetime import date
from typing import Optional
import pandas as pd

@dataclass
class SnapshotFeature:
    customer_id: str
    snapshot_date: date
    recency_days: int
    frequency_365d: int
    monetary_365d: float
    avg_basket_365d: float
    share_discount_orders_90d: float
    email_open_rate_90d: float
    app_sessions_30d: int
    loyalty_points_balance: float
    label_churn: Optional[int]


@dataclass
class Score:
    customer_id: str
    score_date: date
    churn_probability: float
    reason_1: str
    reason_2: str
    reason_3: str
    model_version: str

def validate_no_future_data(data, date_column, snapshot_date, source_name):
    if data is None:
        return

    future_dates = (
        pd.to_datetime(data[date_column]) > pd.Timestamp(snapshot_date)
    )

    if future_dates.any():
        raise ValueError(
            f"Future-dated data found in {source_name}"
        )

def calculate_basic_features(
    transactions,
    snapshot_date,
    email_activity=None,
    app_activity=None,
    loyalty_points=None
):
    validate_no_future_data(
        transactions, "purchase_date", snapshot_date, "transactions"
    )

    validate_no_future_data(
        email_activity, "email_date", snapshot_date, "email activity"
    )

    validate_no_future_data(
        app_activity, "session_date", snapshot_date, "app activity"
    )

    validate_no_future_data(
        loyalty_points, "record_date", snapshot_date, "loyalty points"
    )

    transactions = transactions[
        transactions["purchase_date"] <= snapshot_date
    ].copy()

    start_date = snapshot_date - pd.Timedelta(days=365)

    last_365 = transactions[
        transactions["purchase_date"] > start_date
    ]

    if last_365.empty:
        return None

    recency_days = (
        snapshot_date - transactions["purchase_date"].max()
    ).days

    frequency_365d = len(last_365)

    monetary_365d = last_365["amount"].sum()

    avg_basket_365d = last_365["amount"].mean()

    sorted_dates = last_365["purchase_date"].sort_values(
        ascending=False
    )

    if len(sorted_dates) >= 2:
        days_between_last_two_purchases = (
            sorted_dates.iloc[0] - sorted_dates.iloc[1]
        ).days
    else:
        days_between_last_two_purchases = None

    start_date_90 = snapshot_date - pd.Timedelta(days=90)

    last_90 = transactions[
        transactions["purchase_date"] > start_date_90
    ]

    if last_90.empty:
        share_discount_orders_90d = 0.0
    else:
        share_discount_orders_90d = (
            last_90["discount_used"].sum() / len(last_90)
        )

    categories_bought_365d = last_365["category"].nunique()

    if email_activity is not None:
        email_activity = email_activity[
            (email_activity["email_date"] <= snapshot_date) &
            (email_activity["email_date"] >
             snapshot_date - pd.Timedelta(days=90))
        ]

        if email_activity.empty:
            email_open_rate_90d = 0.0
        else:
            email_open_rate_90d = email_activity["opened"].mean()
    else:
        email_open_rate_90d = 0.0

    if app_activity is not None:
        app_activity = app_activity[
            (app_activity["session_date"] <= snapshot_date) &
            (app_activity["session_date"] >
             snapshot_date - pd.Timedelta(days=30))
        ]

        app_sessions_30d = len(app_activity)
    else:
        app_sessions_30d = 0

    if loyalty_points is not None:
        loyalty_points = loyalty_points[
            loyalty_points["record_date"] <= snapshot_date
        ]

        if loyalty_points.empty:
            loyalty_points_balance = 0.0
        else:
            latest_record = loyalty_points.sort_values(
                "record_date"
            ).iloc[-1]

            loyalty_points_balance = latest_record[
                "loyalty_points_balance"
            ]
    else:
        loyalty_points_balance = 0.0

    return {
        "recency_days": recency_days,
        "frequency_365d": frequency_365d,
        "monetary_365d": monetary_365d,
        "avg_basket_365d": avg_basket_365d,
        "days_between_last_two_purchases": days_between_last_two_purchases,
        "share_discount_orders_90d": share_discount_orders_90d,
        "categories_bought_365d": categories_bought_365d,
        "email_open_rate_90d": email_open_rate_90d,
        "app_sessions_30d": app_sessions_30d,
        "loyalty_points_balance": loyalty_points_balance
    }
