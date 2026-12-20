from churn.data.mysql_loader import load_source_data
from churn.data.snapshot_builder import build_snapshot_dataset

import pandas as pd


print("\n========== BUILDING SNAPSHOT DATASET ==========")

data = load_source_data()
df = build_snapshot_dataset(data)


print("\n========== DATASET VALIDATION ==========")

# 1. Dataset shape
print("Dataset shape:", df.shape)

# 2. Check duplicate customer snapshots
duplicates = df.duplicated(
    subset=["customer_id", "snapshot_date"]
).sum()

print("Duplicate customer snapshots:", duplicates)

# 3. Check missing values
print("\nMissing values:")
print(df.isnull().sum())

# 4. Check target values
print("\nTarget values:")
print(df["label_churn"].value_counts())

invalid_labels = ~df["label_churn"].isin([0, 1])
print("Invalid labels:", invalid_labels.sum())

# 5. Check snapshot dates
print("\nSnapshot date range:")
print("First:", df["snapshot_date"].min())
print("Last:", df["snapshot_date"].max())
print("Unique snapshots:", df["snapshot_date"].nunique())

# 6. Check numerical feature ranges
print("\nNumerical feature summary:")
print(df.describe())

# 7. Check important feature constraints
print("\nFeature constraint checks:")

print(
    "Negative recency values:",
    (df["recency_days"] < 0).sum()
)

print(
    "Negative frequency values:",
    (df["frequency_365d"] < 0).sum()
)

print(
    "Invalid email open rates:",
    (
        (df["email_open_rate_90d"] < 0)
        | (df["email_open_rate_90d"] > 1)
    ).sum()
)

print(
    "Invalid discount shares:",
    (
        (df["share_discount_orders_90d"] < 0)
        | (df["share_discount_orders_90d"] > 1)
    ).sum()
)

# 8. Check missing-value handling requirements
print("\n========== PREPROCESSING DECISIONS ==========")

print(
    "Missing purchase-gap values:",
    df["days_between_last_two_purchases"].isnull().sum()
)

print(
    "Missing loyalty values:",
    df["loyalty_points_balance"].isnull().sum()
)

print("\nDataset validation complete.")