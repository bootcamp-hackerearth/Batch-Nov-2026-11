import pandas as pd
import numpy as np
from pathlib import Path

# Reproducibility
np.random.seed(42)

# Dataset configuration
NUM_CUSTOMERS = 20000
NUM_YEARS = 3

# Output directory
DATA_DIR = Path(__file__).parent

print("Synthetic data generation started...")
print(f"Number of customers: {NUM_CUSTOMERS}")
print(f"Data period: {NUM_YEARS} years")

# Generate customer IDs
customer_ids = [
    f"CUST{i:05d}"
    for i in range(1, NUM_CUSTOMERS + 1)
]

# Generate customer registration dates
start_date = pd.Timestamp("2023-01-01")
end_date = pd.Timestamp("2025-12-31")

registration_dates = pd.to_datetime(
    np.random.choice(
        pd.date_range(start_date, end_date),
        size=NUM_CUSTOMERS
    )
)

# Generate customer information
customers = pd.DataFrame({
    "customer_id": customer_ids,
    "registration_date": registration_dates,
    "age": np.random.randint(18, 71, NUM_CUSTOMERS),
    "gender": np.random.choice(
        ["Male", "Female"],
        size=NUM_CUSTOMERS
    ),
    "city": np.random.choice(
        ["Chennai", "Coimbatore", "Bangalore", "Mumbai", "Delhi"],
        size=NUM_CUSTOMERS
    )
})

print("\nCustomer dataset generated successfully!")
print(customers.head())
print("\nTotal customers:", len(customers))

print("\nGenerating transaction data...")

rng = np.random.default_rng(42)

transaction_start = pd.Timestamp("2023-01-01")
transaction_end = pd.Timestamp("2025-12-31")

months = pd.date_range(
    start=transaction_start,
    end=transaction_end,
    freq="MS"
)

# Select 20% of customers for purchase-frequency decline


# Create a lookup for customer registration dates
registration_lookup = customers.set_index(
    "customer_id"
)["registration_date"]
declining_customers = set(
    rng.choice(
        customer_ids,
        size=int(NUM_CUSTOMERS * 0.20),
        replace=False
    )
)
# Save declining-frequency customer IDs
declining_customers_df = pd.DataFrame({
    "customer_id": sorted(declining_customers)
})

declining_customers_df.to_csv(
    DATA_DIR / "declining_customers.csv",
    index=False
)

print(
    "Declining-frequency customers:",
    len(declining_customers_df)
)
transaction_batches = []

for month in months:

    next_month = month + pd.DateOffset(months=1)

    # Select customers registered before the end of this month
    eligible_ids = registration_lookup[
        registration_lookup < next_month
    ].index.to_numpy()

    # Default monthly purchase rate
    purchase_rates = np.ones(len(eligible_ids))

    # Reduce purchase frequency for selected customers
    if month >= pd.Timestamp("2025-01-01"):

        decline_mask = np.isin(
            eligible_ids,
            list(declining_customers)
        )

        purchase_rates[decline_mask] = 0.25

    # Generate purchase counts in one batch
    purchase_counts = rng.poisson(purchase_rates)

    # Repeat customer IDs according to purchase counts
    purchasing_ids = np.repeat(
        eligible_ids,
        purchase_counts
    )

    number_of_transactions = len(purchasing_ids)

    if number_of_transactions == 0:
        continue

    # Generate transaction details in batches
    random_days = rng.integers(
        0,
        (next_month - month).days,
        size=number_of_transactions
    )

    transaction_dates = (
        month + pd.to_timedelta(random_days, unit="D")
    )

    batch = pd.DataFrame({
        "customer_id": purchasing_ids,
        "transaction_date": transaction_dates,
        "amount": np.round(
            rng.uniform(200, 5000, number_of_transactions),
            2
        ),
        "category": rng.choice(
            [
                "Electronics",
                "Fashion",
                "Groceries",
                "Home",
                "Beauty"
            ],
            size=number_of_transactions
        ),
        "discount_used": rng.choice(
            [True, False],
            size=number_of_transactions,
            p=[0.30, 0.70]
        )
    })

    transaction_batches.append(batch)

    print(
        f"Generated transactions for {month.strftime('%B %Y')}"
    )

# Combine all monthly transaction batches
transactions = pd.concat(
    transaction_batches,
    ignore_index=True
)

# Create unique transaction IDs
transactions.insert(
    0,
    "transaction_id",
    [
        f"TXN{i:08d}"
        for i in range(1, len(transactions) + 1)
    ]
)

print("\nTransaction dataset generated successfully!")
print(transactions.head())
print("\nTotal transactions:", len(transactions))
print(
    "Unique purchasing customers:",
    transactions["customer_id"].nunique()
)
customers.to_csv(
    DATA_DIR / "customers.csv",
    index=False
)

transactions.to_csv(
    DATA_DIR / "transactions.csv",
    index=False
)

print("\nDatasets saved successfully!")
print("customers.csv")
print("transactions.csv")