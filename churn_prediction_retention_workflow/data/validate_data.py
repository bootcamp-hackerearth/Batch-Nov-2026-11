
import pandas as pd
from pathlib import Path

# Locate the data folder
DATA_DIR = Path(__file__).parent

# Load generated datasets
customers = pd.read_csv(DATA_DIR / "customers.csv")
transactions = pd.read_csv(DATA_DIR / "transactions.csv")

print("DATASET VALIDATION STARTED")

# 1. Check dataset dimensions
print("\n1. Dataset dimensions")
print("Customers:", customers.shape)
print("Transactions:", transactions.shape)

# 2. Check missing values
print("\n2. Missing values")
print("Customer missing values:")
print(customers.isnull().sum())

print("\nTransaction missing values:")
print(transactions.isnull().sum())

# 3. Check duplicate records
print("\n3. Duplicate records")
print("Duplicate customer IDs:",
      customers["customer_id"].duplicated().sum())

print("Duplicate transaction IDs:",
      transactions["transaction_id"].duplicated().sum())

# 4. Check invalid transaction amounts
print("\n4. Transaction amount validation")
print("Invalid amounts:",
      (transactions["amount"] <= 0).sum())

# 5. Check customer references
print("\n5. Customer reference validation")

invalid_customer_ids = (
    ~transactions["customer_id"].isin(customers["customer_id"])
).sum()

print("Transactions with unknown customer IDs:", invalid_customer_ids)

# 6. Check transaction date range
transactions["transaction_date"] = pd.to_datetime(
    transactions["transaction_date"]
)

print("\n6. Transaction date range")
print("First transaction:", transactions["transaction_date"].min())
print("Last transaction:", transactions["transaction_date"].max())

print("\nDATASET VALIDATION COMPLETED")
