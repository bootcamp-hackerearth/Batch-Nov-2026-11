
from pathlib import Path
import sys

import pandas as pd


# =========================================
# 1. PROJECT CONFIGURATION
# =========================================

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from database.connection import engine


DATA_DIR = PROJECT_DIR / "data"

OUTPUT_PATH = (
    DATA_DIR / "customer_scoring_snapshot_mysql.csv"
)

HISTORY_DAYS = 365

SCORING_SNAPSHOT_DATE = pd.Timestamp("2026-07-01")


# Must match models/training_service.py exactly.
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
]


# =========================================
# 2. LOAD MYSQL SOURCE TABLES
# =========================================

def load_source_tables():

    print("\n1. Loading source tables from MySQL...")

    queries = {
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

        "email_events": """
            SELECT
                customer_id,
                campaign_month,
                opened
            FROM email_event
        """,

        "app_activity": """
            SELECT
                customer_id,
                activity_month,
                sessions
            FROM app_activity_month
        """,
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

    print("\n2. Standardizing source data...")

    orders = tables["orders"].copy()
    email_events = tables["email_events"].copy()
    app_activity = tables["app_activity"].copy()

    # -------------------------------------
    # Orders
    # -------------------------------------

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

    if orders["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs detected.")

    if orders[
        ["customer_id", "purchase_date", "net_amount"]
    ].isna().any().any():

        raise ValueError(
            "Missing required order information."
        )

    if (orders["net_amount"] <= 0).any():
        raise ValueError(
            "Non-positive order amounts detected."
        )

    if (
        (orders["discount_pct"] < 0) |
        (orders["discount_pct"] > 100)
    ).any():

        raise ValueError(
            "Invalid discount percentages detected."
        )

    # -------------------------------------
    # Email events
    # -------------------------------------

    email_events["campaign_month"] = pd.to_datetime(
        email_events["campaign_month"],
        errors="coerce",
    ).dt.normalize()

    email_events["opened"] = pd.to_numeric(
        email_events["opened"],
        errors="coerce",
    )

    if email_events[
        ["customer_id", "campaign_month", "opened"]
    ].isna().any().any():

        raise ValueError(
            "Missing email-event information."
        )

    if not email_events["opened"].isin([0, 1]).all():
        raise ValueError(
            "Invalid email opened values."
        )

    # -------------------------------------
    # App activity
    # -------------------------------------

    app_activity["activity_month"] = pd.to_datetime(
        app_activity["activity_month"],
        errors="coerce",
    ).dt.normalize()

    app_activity["sessions"] = pd.to_numeric(
        app_activity["sessions"],
        errors="coerce",
    )

    if app_activity[
        ["customer_id", "activity_month", "sessions"]
    ].isna().any().any():

        raise ValueError(
            "Missing app activity information."
        )

    if (app_activity["sessions"] < 0).any():
        raise ValueError(
            "Negative app sessions detected."
        )

    print("Source data standardization completed.")

    return orders, email_events, app_activity


# =========================================
# 4. GENERATE SCORING SNAPSHOT
# =========================================

def generate_scoring_snapshot(
    orders,
    email_events,
    app_activity,
):

    print("\n3. Generating customer scoring snapshot...")

    snapshot_date = SCORING_SNAPSHOT_DATE

    history_start = (
        snapshot_date -
        pd.Timedelta(days=HISTORY_DAYS)
    )

    print("Scoring snapshot date:", snapshot_date.date())

    # -------------------------------------
    # Historical orders: previous 365 days
    # -------------------------------------

    historical = orders[
        (orders["purchase_date"] > history_start) &
        (orders["purchase_date"] <= snapshot_date)
    ].copy()

    if historical.empty:
        raise ValueError(
            "No historical orders found for scoring."
        )

    historical = historical.sort_values(
        ["customer_id", "purchase_date", "order_id"]
    )

    # -------------------------------------
    # Purchase features
    # -------------------------------------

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

    # -------------------------------------
    # Days between latest two purchases
    # -------------------------------------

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

    # -------------------------------------
    # Discount share: previous 90 days
    # -------------------------------------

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
        .groupby("customer_id")["discount_used"]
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

    # -------------------------------------
    # Email open rate: previous 3 months
    # -------------------------------------

    email_start = (
        snapshot_date - pd.DateOffset(months=3)
    )

    monthly_emails = email_events[
        (email_events["campaign_month"] >= email_start) &
        (email_events["campaign_month"] < snapshot_date)
    ]

    email_features = (
        monthly_emails.groupby("customer_id")["opened"]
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

    # Missing email activity remains NaN.
    # LightGBM can handle missing feature values.

    # -------------------------------------
    # App activity: previous calendar month
    # -------------------------------------

    previous_month = (
        snapshot_date - pd.DateOffset(months=1)
    ).replace(day=1)

    monthly_app = app_activity[
        app_activity["activity_month"] == previous_month
    ]

    app_features = (
        monthly_app.groupby("customer_id")["sessions"]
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

    # Same assumption as the training pipeline:
    # no monthly app record means zero recorded sessions.

    features["app_sessions_30d"] = (
        features["app_sessions_30d"].fillna(0)
    )

    # -------------------------------------
    # Final metadata
    # -------------------------------------

    features["customer_id"] = (
        features["customer_id"].astype(str)
    )

    features["snapshot_date"] = snapshot_date

    features.drop(
        columns=["last_purchase_date"],
        inplace=True,
    )

    # Select exactly the model's nine features.
    output_columns = [
        "customer_id",
        "snapshot_date",
    ] + FEATURE_COLUMNS

    features = features[output_columns].copy()

    return features


# =========================================
# 5. VALIDATE SCORING SNAPSHOT
# =========================================

def validate_scoring_snapshot(dataset):

    print("\n4. Validating scoring snapshot...")

    required_columns = [
        "customer_id",
        "snapshot_date",
    ] + FEATURE_COLUMNS

    missing_columns = (
        set(required_columns) - set(dataset.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing columns: {sorted(missing_columns)}"
        )

    if dataset.empty:
        raise ValueError(
            "Scoring snapshot contains no customers."
        )

    if dataset.duplicated(
        ["customer_id", "snapshot_date"]
    ).any():

        raise ValueError(
            "Duplicate customer snapshots detected."
        )

    if dataset["customer_id"].isna().any():
        raise ValueError(
            "Missing customer IDs detected."
        )

    if dataset["snapshot_date"].isna().any():
        raise ValueError(
            "Missing snapshot dates detected."
        )

    if not (
        dataset["snapshot_date"] == SCORING_SNAPSHOT_DATE
    ).all():

        raise ValueError(
            "Unexpected scoring snapshot date."
        )

    if (dataset["frequency_365d"] < 1).any():
        raise ValueError(
            "Invalid purchase frequency detected."
        )

    if (dataset["recency_days"] < 0).any():
        raise ValueError(
            "Negative recency values detected."
        )

    if (dataset["monetary_365d"] <= 0).any():
        raise ValueError(
            "Invalid monetary values detected."
        )

    if (
        (dataset["share_discount_orders_90d"] < 0) |
        (dataset["share_discount_orders_90d"] > 1)
    ).any():

        raise ValueError(
            "Invalid discount share detected."
        )

    email_rates = dataset["email_open_rate_90d"].dropna()

    if (
        (email_rates < 0) |
        (email_rates > 1)
    ).any():

        raise ValueError(
            "Invalid email open rates detected."
        )

    if (dataset["app_sessions_30d"] < 0).any():
        raise ValueError(
            "Negative app sessions detected."
        )

    if dataset[FEATURE_COLUMNS].isna().all().any():
        raise ValueError(
            "At least one model feature contains only missing values."
        )

    print("Validation successful.")

    print("Dataset shape:", dataset.shape)

    print(
        "Snapshot date:",
        dataset["snapshot_date"].iloc[0].date(),
    )

    print(
        "Unique customers:",
        dataset["customer_id"].nunique(),
    )

    print("\nMissing feature values:")

    print(
        dataset[FEATURE_COLUMNS].isna().sum().to_string()
    )

    print("\nFeature summary:")

    print(
        dataset[FEATURE_COLUMNS].describe().round(2).to_string()
    )

    return dataset


# =========================================
# 6. MAIN EXECUTION
# =========================================

def main():

    print("=" * 65)
    print("MYSQL CUSTOMER SCORING SNAPSHOT GENERATION")
    print("=" * 65)

    tables = load_source_tables()

    (
        orders,
        email_events,
        app_activity,
    ) = standardize_source_tables(tables)

    # -------------------------------------
    # Check historical source coverage
    # -------------------------------------

    max_order_date = orders["purchase_date"].max()

    required_latest_date = (
        SCORING_SNAPSHOT_DATE -
        pd.Timedelta(days=1)
    )

    if max_order_date < required_latest_date:

        raise ValueError(
            "Order data does not cover the day before "
            "the scoring snapshot date."
        )

    print("\nLatest source order date:", max_order_date.date())

    print(
        "Required historical coverage through:",
        required_latest_date.date(),
    )

    # -------------------------------------
    # Generate features without churn labels
    # -------------------------------------

    dataset = generate_scoring_snapshot(
        orders=orders,
        email_events=email_events,
        app_activity=app_activity,
    )

    dataset = validate_scoring_snapshot(dataset)

    # -------------------------------------
    # Save scoring dataset
    # -------------------------------------

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    dataset.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    print("\n" + "=" * 65)
    print("SCORING SNAPSHOT GENERATION COMPLETED")
    print("=" * 65)

    print("Output:", OUTPUT_PATH)
    print("Records:", len(dataset))
    print("Columns:", len(dataset.columns))
    print("Features:", len(FEATURE_COLUMNS))
    print("Snapshot date:", SCORING_SNAPSHOT_DATE.date())


if __name__ == "__main__":
    main()
