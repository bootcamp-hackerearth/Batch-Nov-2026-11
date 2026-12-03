import pandas as pd
import numpy as np
from pathlib import Path


# =========================================
# 1. PROJECT CONFIGURATION
# =========================================

DATA_DIR = Path(__file__).parent

HISTORY_DAYS = 365
FUTURE_DAYS = 90

START_SNAPSHOT = pd.Timestamp("2024-07-01")
END_SNAPSHOT = pd.Timestamp("2025-10-01")

print("=" * 60)
print("MONTHLY CHURN PREDICTION DATASET PREPARATION")
print("=" * 60)


# =========================================
# 2. LOAD DATASETS
# =========================================

print("\n1. Loading datasets...")

customers = pd.read_csv(DATA_DIR / "customers.csv")
transactions = pd.read_csv(DATA_DIR / "transactions.csv")
engagement = pd.read_csv(DATA_DIR / "engagement.csv")

print("Customers:", len(customers))
print("Transactions:", len(transactions))
print("Engagement:", len(engagement))


# =========================================
# 3. STANDARDIZE DATA
# =========================================

print("\n2. Standardizing datasets...")

transactions = transactions.rename(
    columns={"transaction_date": "purchase_date"}
)

transactions["purchase_date"] = pd.to_datetime(
    transactions["purchase_date"],
    errors="coerce"
)

customers["registration_date"] = pd.to_datetime(
    customers["registration_date"],
    errors="coerce"
)

transactions = transactions.dropna(
    subset=["customer_id", "purchase_date", "amount"]
)

required_transaction_columns = {
    "customer_id",
    "purchase_date",
    "amount",
    "category",
    "discount_used"
}

required_engagement_columns = {
    "customer_id",
    "email_open_rate_90d",
    "app_sessions_30d",
    "loyalty_points_balance"
}

if not required_transaction_columns.issubset(
    transactions.columns
):
    raise ValueError("Required transaction columns are missing.")

if not required_engagement_columns.issubset(
    engagement.columns
):
    raise ValueError("Required engagement columns are missing.")

transactions["discount_used"] = (
    transactions["discount_used"]
    .fillna(False)
    .astype(bool)
)

print("Dataset columns verified!")


# =========================================
# 4. MERGE CUSTOMER AND ENGAGEMENT DATA
# =========================================

print("\n3. Merging customer and engagement data...")

customer_data = customers.merge(
    engagement,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

engagement_columns = [
    "email_open_rate_90d",
    "app_sessions_30d",
    "loyalty_points_balance"
]

if customer_data[engagement_columns].isna().any().any():
    raise ValueError("Missing engagement records detected.")

print("Merged customer records:", len(customer_data))


# =========================================
# 5. DEFINE SNAPSHOT DATES
# =========================================

print("\n4. Preparing monthly snapshot dates...")

snapshot_dates = pd.date_range(
    start=START_SNAPSHOT,
    end=END_SNAPSHOT,
    freq="MS"
)

print("Number of snapshots:", len(snapshot_dates))
print("First snapshot:", snapshot_dates[0].date())
print("Last snapshot:", snapshot_dates[-1].date())

max_transaction_date = transactions["purchase_date"].max()

final_future_end = (
    END_SNAPSHOT + pd.Timedelta(days=FUTURE_DAYS)
)

if max_transaction_date < final_future_end:
    raise ValueError(
        "Transaction data does not cover the final label window."
    )


# =========================================
# 6. GENERATE FEATURES AND LABELS
# =========================================

print("\n5. Generating monthly customer features and labels...")

all_snapshots = []

for snapshot_date in snapshot_dates:

    history_start = (
        snapshot_date - pd.Timedelta(days=HISTORY_DAYS)
    )

    future_end = (
        snapshot_date + pd.Timedelta(days=FUTURE_DAYS)
    )

    print(
        "\nProcessing snapshot:",
        snapshot_date.date()
    )

    # Historical transactions: previous 365 days
    historical = transactions[
        (transactions["purchase_date"] > history_start) &
        (transactions["purchase_date"] <= snapshot_date)
    ].copy()

    # Future transactions: next 90 days
    future = transactions[
        (transactions["purchase_date"] > snapshot_date) &
        (transactions["purchase_date"] <= future_end)
    ]

    if historical.empty:
        print("No historical transactions. Skipping.")
        continue

    # Add engagement information
    historical = historical.merge(
        customer_data[
            [
                "customer_id",
                "email_open_rate_90d",
                "app_sessions_30d",
                "loyalty_points_balance"
            ]
        ],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # Calculate customer-level features
    features = historical.groupby(
        "customer_id"
    ).agg(
        last_purchase_date=(
            "purchase_date",
            "max"
        ),
        frequency_365d=(
            "purchase_date",
            "count"
        ),
        monetary_365d=(
            "amount",
            "sum"
        ),
        avg_basket_365d=(
            "amount",
            "mean"
        ),
        categories_bought_365d=(
            "category",
            "nunique"
        ),
        email_open_rate_90d=(
            "email_open_rate_90d",
            "first"
        ),
        app_sessions_30d=(
            "app_sessions_30d",
            "first"
        ),
        loyalty_points_balance=(
            "loyalty_points_balance",
            "first"
        )
    ).reset_index()

    # Calculate recency
    features["recency_days"] = (
        snapshot_date - features["last_purchase_date"]
    ).dt.days

    features.drop(
        columns=["last_purchase_date"],
        inplace=True
    )

    # Calculate days between last two purchases
    sorted_history = historical.sort_values(
        ["customer_id", "purchase_date"]
    )

    sorted_history["purchase_gap"] = (
        sorted_history.groupby("customer_id")[
            "purchase_date"
        ].diff().dt.days
    )

    purchase_gaps = (
        sorted_history.groupby("customer_id")[
            "purchase_gap"
        ].last()
        .rename("days_between_last_two_purchases")
        .reset_index()
    )

    features = features.merge(
        purchase_gaps,
        on="customer_id",
        how="left",
        validate="one_to_one"
    )

    # Calculate discount share during previous 90 days
    recent_transactions = historical[
        historical["purchase_date"] >
        snapshot_date - pd.Timedelta(days=90)
    ]

    discount_features = (
        recent_transactions.groupby("customer_id")[
            "discount_used"
        ].mean()
        .rename("share_discount_orders_90d")
        .reset_index()
    )

    features = features.merge(
        discount_features,
        on="customer_id",
        how="left",
        validate="one_to_one"
    )

    features["share_discount_orders_90d"] = (
        features["share_discount_orders_90d"].fillna(0)
    )

    # Generate churn labels
    future_customers = set(
        future["customer_id"].unique()
    )

    features["label_churn"] = (
        ~features["customer_id"].isin(future_customers)
    )

    # Add snapshot date
    features["snapshot_date"] = snapshot_date

    all_snapshots.append(features)

    print("Customers:", len(features))
    print(
        "Churn rate:",
        round(features["label_churn"].mean() * 100, 2),
        "%"
    )


# =========================================
# 7. COMBINE ALL SNAPSHOTS
# =========================================

print("\n6. Combining monthly snapshots...")

if not all_snapshots:
    raise ValueError("No snapshots were generated.")

final_dataset = pd.concat(
    all_snapshots,
    ignore_index=True
)

feature_columns = [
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
    "label_churn"
]

final_dataset = final_dataset[feature_columns]


# =========================================
# 8. VALIDATE FINAL DATASET
# =========================================

print("\n7. Validating final dataset...")

duplicate_count = final_dataset.duplicated(
    ["customer_id", "snapshot_date"]
).sum()

if duplicate_count > 0:
    raise ValueError("Duplicate customer snapshots detected.")

print("Dataset shape:", final_dataset.shape)
print("Unique snapshot dates:", final_dataset["snapshot_date"].nunique())
print("Duplicate customer snapshots:", duplicate_count)
print("Missing values:", final_dataset.isnull().sum().sum())

print("\nRecords per snapshot:")
print(
    final_dataset.groupby("snapshot_date")["customer_id"]
    .count()
    .to_string()
)

print("\nOverall churn distribution:")
print(
    final_dataset["label_churn"]
    .value_counts()
)

print("\nOverall churn rate:")
print(
    round(final_dataset["label_churn"].mean() * 100, 2),
    "%"
)


# =========================================
# 9. SAVE DATASET
# =========================================

output_path = DATA_DIR / "customer_snapshot_dataset.csv"

final_dataset.to_csv(
    output_path,
    index=False
)

print("\n" + "=" * 60)
print("MONTHLY DATASET PREPARATION COMPLETED!")
print("=" * 60)

print("Saved file:", output_path.name)
print("Total records:", len(final_dataset))
print("Total columns:", len(final_dataset.columns))
print("Snapshot dates:", final_dataset["snapshot_date"].nunique())