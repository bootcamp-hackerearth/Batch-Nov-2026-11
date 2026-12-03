
import pandas as pd
from pathlib import Path

# Locate the data folder
DATA_DIR = Path(__file__).parent

# Load engagement dataset
engagement = pd.read_csv(
    DATA_DIR / "engagement.csv"
)

print("ENGAGEMENT DATA VALIDATION STARTED")

# 1. Check dataset dimensions
print("\n1. Dataset dimensions")
print("Engagement records:", engagement.shape)

# 2. Check missing values
print("\n2. Missing values")
print(engagement.isnull().sum())

# 3. Check duplicate customer IDs
print("\n3. Duplicate customer IDs")
print(
    engagement["customer_id"].duplicated().sum()
)

# 4. Validate email open rate
print("\n4. Email open rate validation")

invalid_email_rates = (
    (engagement["email_open_rate_90d"] < 0) |
    (engagement["email_open_rate_90d"] > 1)
).sum()

print("Invalid email open rates:", invalid_email_rates)

# 5. Validate app sessions
print("\n5. App session validation")

invalid_sessions = (
    engagement["app_sessions_30d"] < 0
).sum()

print("Invalid app sessions:", invalid_sessions)

# 6. Validate loyalty points
print("\n6. Loyalty points validation")

invalid_loyalty = (
    engagement["loyalty_points_balance"] < 0
).sum()

print("Invalid loyalty balances:", invalid_loyalty)

# 7. Check customer references
customers = pd.read_csv(
    DATA_DIR / "customers.csv"
)

unknown_customers = (
    ~engagement["customer_id"].isin(
        customers["customer_id"]
    )
).sum()

print("\n7. Customer reference validation")
print("Unknown customer IDs:", unknown_customers)

print("\nENGAGEMENT DATA VALIDATION COMPLETED")