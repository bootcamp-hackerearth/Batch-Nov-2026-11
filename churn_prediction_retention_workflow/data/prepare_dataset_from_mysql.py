
from pathlib import Path

import numpy as np
import pandas as pd
import sys


# =========================================
# 1. PROJECT CONFIGURATION
# =========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from database.connection import engine


DATA_DIR = PROJECT_DIR / "data"

OUTPUT_PATH = DATA_DIR / "customer_snapshot_dataset_mysql.csv"

HISTORY_DAYS = 365
FUTURE_DAYS = 90

START_SNAPSHOT = pd.Timestamp("2024-07-01")
END_SNAPSHOT = pd.Timestamp("2026-04-01")

FEATURE_COLUMNS = [
    "recency_days",
    "frequency_365d",
    "monetary_365d",
    "avg_basket_365d",
    "days_between_last_two_purchases",
    "share_discount_orders_90d",
    "categories_bought_365d",
    "email_open_rate_90d",
    "app_sessions_30d",
    "loyalty_points_balance",
]


# =========================================
# 2. LOAD MYSQL SOURCE TABLES
# =========================================

def load_source_tables():

    print("\n1. Loading source tables from MySQL...")

    queries = {
        "customers": "SELECT * FROM customer",
        "orders": """
            SELECT
                o.order_id,
                o.customer_id,
                o.order_datetime,
                o.net_amount,
                o.discount_pct,
                pc.category_name
            FROM orders o
            JOIN product_category pc
                ON o.category_id = pc.category_id
        """,
        "email_events": "SELECT * FROM email_event",
        "app_activity": "SELECT * FROM app_activity_month",
        "loyalty": "SELECT * FROM loyalty_account",
    }

    tables = {}

    with engine.connect() as connection:

        for name, query in queries.items():

            tables[name] = pd.read_sql(
                query,
                connection,
            )

            print(
                f"{name}: {len(tables[name])} records"
            )

    return tables


# =========================================
# 3. STANDARDIZE SOURCE DATA
# =========================================

def standardize_source_tables(tables):

    print("\n2. Standardizing source tables...")

    customers = tables["customers"].copy()
    orders = tables["orders"].copy()
    email_events = tables["email_events"].copy()
    app_activity = tables["app_activity"].copy()
    loyalty = tables["loyalty"].copy()

    # Customer dates
    customers["signup_date"] = pd.to_datetime(
        customers["signup_date"],
        errors="coerce",
    ).dt.normalize()

    # Order dates
    orders["purchase_date"] = pd.to_datetime(
        orders["order_datetime"],
        errors="coerce",
    ).dt.normalize()

    orders["net_amount"] = pd.to_numeric(
        orders["net_amount"],
        errors="coerce",
    )

    orders["discount_pct"] = pd.to_numeric(
        orders["discount_pct"],
        errors="coerce",
    )

    # Email dates
    email_events["campaign_month"] = pd.to_datetime(
        email_events["campaign_month"],
        errors="coerce",
    ).dt.normalize()

    email_events["opened"] = pd.to_numeric(
        email_events["opened"],
        errors="coerce",
    )

    # App activity dates
    app_activity["activity_month"] = pd.to_datetime(
        app_activity["activity_month"],
        errors="coerce",
    ).dt.normalize()

    app_activity["sessions"] = pd.to_numeric(
        app_activity["sessions"],
        errors="coerce",
    )

    # Loyalty dates
    loyalty["updated_on"] = pd.to_datetime(
        loyalty["updated_on"],
        errors="coerce",
    ).dt.normalize()

    loyalty["points_balance"] = pd.to_numeric(
        loyalty["points_balance"],
        errors="coerce",
    )

    # Required source validations
    if customers["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer IDs detected.")

    if orders["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs detected.")

    if orders[
        ["customer_id", "purchase_date", "net_amount"]
    ].isna().any().any():

        raise ValueError(
            "Missing required order information."
        )

    if (orders["net_amount"] <= 0).any():
        raise ValueError("Non-positive order amounts detected.")

    if (
        (orders["discount_pct"] < 0) |
        (orders["discount_pct"] > 100)
    ).any():

        raise ValueError("Invalid discount percentages detected.")

    if email_events[
        ["customer_id", "campaign_month", "opened"]
    ].isna().any().any():

        raise ValueError("Missing email-event information.")

    if not email_events["opened"].isin([0, 1]).all():
        raise ValueError("Invalid email opened values.")

    if app_activity[
        ["customer_id", "activity_month", "sessions"]
    ].isna().any().any():

        raise ValueError("Missing app activity information.")

    if (app_activity["sessions"] < 0).any():
        raise ValueError("Negative app sessions detected.")

    print("Source data standardization completed.")

    return (
        customers,
        orders,
        email_events,
        app_activity,
        loyalty,
    )


# =========================================
# 4. GENERATE MONTHLY CUSTOMER SNAPSHOTS
# =========================================

def generate_customer_snapshots(
    customers,
    orders,
    email_events,
    app_activity,
    loyalty,
):

    print("\n3. Generating monthly customer snapshots...")

    snapshot_dates = pd.date_range(
        start=START_SNAPSHOT,
        end=END_SNAPSHOT,
        freq="MS",
    )

    all_snapshots = []

    for snapshot_date in snapshot_dates:

        print(
            "\nProcessing:",
            snapshot_date.date(),
        )

        history_start = (
            snapshot_date -
            pd.Timedelta(days=HISTORY_DAYS)
        )

        future_end = (
            snapshot_date +
            pd.Timedelta(days=FUTURE_DAYS)
        )

        # Historical orders:
        # (snapshot - 365 days, snapshot]
        historical = orders[
            (orders["purchase_date"] > history_start) &
            (orders["purchase_date"] <= snapshot_date)
        ].copy()

        # Future orders:
        # (snapshot, snapshot + 90 days]
        future = orders[
            (orders["purchase_date"] > snapshot_date) &
            (orders["purchase_date"] <= future_end)
        ]

        if historical.empty:
            print("No historical orders. Skipping.")
            continue

        # ---------------------------------
        # Purchase features
        # ---------------------------------

        historical = historical.sort_values(
            ["customer_id", "purchase_date", "order_id"]
        )

        features = historical.groupby(
            "customer_id"
        ).agg(
            last_purchase_date=(
                "purchase_date",
                "max",
            ),
            frequency_365d=(
                "order_id",
                "count",
            ),
            monetary_365d=(
                "net_amount",
                "sum",
            ),
            avg_basket_365d=(
                "net_amount",
                "mean",
            ),
            categories_bought_365d=(
                "category_name",
                "nunique",
            ),
        ).reset_index()

        features["recency_days"] = (
            snapshot_date -
            features["last_purchase_date"]
        ).dt.days

        # Days between the latest two purchases
        historical["purchase_gap"] = (
            historical.groupby("customer_id")[
                "purchase_date"
            ].diff().dt.days
        )

        purchase_gaps = historical.groupby(
            "customer_id"
        )["purchase_gap"].last()

        features = features.merge(
            purchase_gaps.rename(
                "days_between_last_two_purchases"
            ),
            on="customer_id",
            how="left",
            validate="one_to_one",
        )

        # ---------------------------------
        # Discount share: previous 90 days
        # ---------------------------------

        recent_orders = historical[
            historical["purchase_date"] >
            snapshot_date - pd.Timedelta(days=90)
        ].copy()

        discount_features = (
            recent_orders.assign(
                discount_used=(
                    recent_orders["discount_pct"] > 0
                )
            )
            .groupby("customer_id")[
                "discount_used"
            ]
            .mean()
            .rename("share_discount_orders_90d")
            .reset_index()
        )

        features = features.merge(
            discount_features,
            on="customer_id",
            how="left",
            validate="one_to_one",
        )

        features["share_discount_orders_90d"] = (
            features["share_discount_orders_90d"].fillna(0)
        )

        # ---------------------------------
        # Email open rate
        # Previous three calendar months
        # ---------------------------------

        email_start = (
            snapshot_date - pd.DateOffset(months=3)
        )

        monthly_emails = email_events[
            (email_events["campaign_month"] >= email_start) &
            (email_events["campaign_month"] < snapshot_date)
        ]

        email_features = (
            monthly_emails.groupby("customer_id")[
                "opened"
            ]
            .mean()
            .rename("email_open_rate_90d")
            .reset_index()
        )

        features = features.merge(
            email_features,
            on="customer_id",
            how="left",
            validate="one_to_one",
        )

        # No email events means engagement is unknown.
        # Preserve missing values instead of inventing a rate.

        # ---------------------------------
        # App activity proxy
        # Previous calendar month
        # ---------------------------------

        previous_month = (
            snapshot_date - pd.DateOffset(months=1)
        )

        previous_month = previous_month.replace(day=1)

        monthly_app = app_activity[
            app_activity["activity_month"] ==
            previous_month
        ]

        app_features = (
            monthly_app.groupby("customer_id")[
                "sessions"
            ]
            .sum()
            .rename("app_sessions_30d")
            .reset_index()
        )

        features = features.merge(
            app_features,
            on="customer_id",
            how="left",
            validate="one_to_one",
        )

        # Assumption: no row for a customer in the
        # monthly activity table means zero recorded sessions.
        features["app_sessions_30d"] = (
            features["app_sessions_30d"].fillna(0)
        )

        # ---------------------------------
        # Historical loyalty balance
        # ---------------------------------

        # Loyalty source has only June 2026 balances.
        # Do not use these values for 2024-2025 snapshots.

        features["loyalty_points_balance"] = np.nan

        # ---------------------------------
        # Churn label
        # ---------------------------------

        future_customers = set(
            future["customer_id"].unique()
        )

        features["label_churn"] = (
            ~features["customer_id"].isin(
                future_customers
            )
        ).astype(int)

        # ---------------------------------
        # Final snapshot metadata
        # ---------------------------------

        features["customer_id"] = (
            features["customer_id"].astype(str)
        )

        features["snapshot_date"] = snapshot_date

        features.drop(
            columns=["last_purchase_date"],
            inplace=True,
        )

        all_snapshots.append(features)

        print("Eligible customers:", len(features))

        print(
            "Churn rate:",
            round(
                features["label_churn"].mean() * 100,
                2,
            ),
            "%",
        )

    if not all_snapshots:
        raise ValueError("No customer snapshots generated.")

    return pd.concat(
        all_snapshots,
        ignore_index=True,
    )


# =========================================
# 5. VALIDATE FINAL DATASET
# =========================================

def validate_dataset(dataset):

    print("\n4. Validating generated dataset...")

    expected_columns = [
        "customer_id",
        "snapshot_date",
        "recency_days",
        "frequency_365d",
        "monetary_365d",
        "avg_basket_365d",
        "days_between_last_two_purchases",
        "share_discount_orders_90d",
        "categories_bought_365d",
        "email_open_rate_90d",
        "app_sessions_30d",
        "loyalty_points_balance",
        "label_churn",
    ]

    dataset = dataset[expected_columns].copy()

    if dataset.duplicated(
        ["customer_id", "snapshot_date"]
    ).any():

        raise ValueError(
            "Duplicate customer snapshots detected."
        )

    if dataset["label_churn"].isna().any():
        raise ValueError("Missing churn labels detected.")

    if not dataset["label_churn"].isin([0, 1]).all():
        raise ValueError("Invalid churn labels detected.")

    if (dataset["recency_days"] < 0).any():
        raise ValueError("Negative recency values detected.")

    if (dataset["frequency_365d"] < 1).any():
        raise ValueError("Invalid purchase frequency detected.")

    if (dataset["monetary_365d"] <= 0).any():
        raise ValueError("Invalid monetary values detected.")

    if (
        (dataset["share_discount_orders_90d"] < 0) |
        (dataset["share_discount_orders_90d"] > 1)
    ).any():

        raise ValueError("Invalid discount share detected.")

    if (
        (dataset["email_open_rate_90d"].dropna() < 0) |
        (dataset["email_open_rate_90d"].dropna() > 1)
    ).any():

        raise ValueError("Invalid email open rates detected.")

    if (dataset["app_sessions_30d"] < 0).any():
        raise ValueError("Negative app sessions detected.")

    print("Dataset shape:", dataset.shape)

    print(
        "Snapshot dates:",
        dataset["snapshot_date"].nunique(),
    )

    print(
        "Duplicate snapshots:",
        dataset.duplicated(
            ["customer_id", "snapshot_date"]
        ).sum(),
    )

    print("\nMissing values:")

    print(
        dataset.isna().sum().to_string()
    )

    print("\nRecords per snapshot:")

    print(
        dataset.groupby("snapshot_date")[
            "customer_id"
        ].count().to_string()
    )

    print("\nChurn distribution:")

    print(
        dataset["label_churn"].value_counts().to_string()
    )

    print("\nOverall churn rate:")

    print(
        round(
            dataset["label_churn"].mean() * 100,
            2,
        ),
        "%",
    )

    return dataset


# =========================================
# 6. MAIN EXECUTION
# =========================================

def main():

    print("=" * 65)
    print("MYSQL CUSTOMER SNAPSHOT DATASET GENERATION")
    print("=" * 65)

    tables = load_source_tables()

    (
        customers,
        orders,
        email_events,
        app_activity,
        loyalty,
    ) = standardize_source_tables(tables)

    # Confirm future label coverage
    max_order_date = orders["purchase_date"].max()

    required_final_date = (
        END_SNAPSHOT +
        pd.Timedelta(days=FUTURE_DAYS)
    )

    if max_order_date < required_final_date:

        raise ValueError(
            "Orders do not cover the final 90-day label window."
        )

    dataset = generate_customer_snapshots(
        customers,
        orders,
        email_events,
        app_activity,
        loyalty,
    )

    dataset = validate_dataset(dataset)

    # Save to a NEW file.
    # Existing training dataset remains untouched.

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    dataset.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    print("\n" + "=" * 65)
    print("MYSQL DATASET GENERATION COMPLETED")
    print("=" * 65)

    print("Output:", OUTPUT_PATH)
    print("Records:", len(dataset))
    print("Columns:", len(dataset.columns))
    print("Snapshots:", dataset["snapshot_date"].nunique())


if __name__ == "__main__":
    main()
