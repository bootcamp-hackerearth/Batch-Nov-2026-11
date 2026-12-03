
import pandas as pd
import numpy as np
from pathlib import Path

# Reproducibility
rng = np.random.default_rng(42)

# Locate the data folder
DATA_DIR = Path(__file__).parent

# Load existing customer and transaction datasets
customers = pd.read_csv(DATA_DIR / "customers.csv")
transactions = pd.read_csv(DATA_DIR / "transactions.csv")

print("CUSTOMER ENGAGEMENT DATA GENERATION STARTED")

print("\nCustomers loaded:", len(customers))
print("Transactions loaded:", len(transactions))



print("\nGenerating email engagement data...")

email_records = []

for customer_id in customers["customer_id"]:

    # Generate the number of emails sent
    emails_sent = rng.integers(5, 21)

    # Generate email open probability
    open_probability = rng.uniform(0.10, 0.90)

    # Simulate how many emails the customer opened
    emails_opened = rng.binomial(
        emails_sent,
        open_probability
    )

    # Calculate email open rate
    email_open_rate = emails_opened / emails_sent

    email_records.append({
        "customer_id": customer_id,
        "emails_sent_90d": emails_sent,
        "emails_opened_90d": emails_opened,
        "email_open_rate_90d": round(email_open_rate, 4)
    })

email_data = pd.DataFrame(email_records)

print("\nEmail engagement generated successfully!")
print(email_data.head())
print("\nTotal email records:", len(email_data))


print("\nGenerating app session data...")

app_records = []

for customer_id in customers["customer_id"]:

    # Generate the number of app sessions in the last 30 days
    app_sessions = rng.poisson(lam=8)

    # Generate average session duration in minutes
    avg_session_duration = round(
        rng.uniform(2, 30), 2
    )

    app_records.append({
        "customer_id": customer_id,
        "app_sessions_30d": app_sessions,
        "avg_session_duration_30d": avg_session_duration
    })

app_data = pd.DataFrame(app_records)

print("\nApp session data generated successfully!")
print(app_data.head())
print("\nTotal app records:", len(app_data))

print("\nGenerating loyalty points data...")

loyalty_records = []

for customer_id in customers["customer_id"]:

    # Generate loyalty points balance
    loyalty_points = rng.integers(0, 5001)

    loyalty_records.append({
        "customer_id": customer_id,
        "loyalty_points_balance": loyalty_points
    })

loyalty_data = pd.DataFrame(loyalty_records)

print("\nLoyalty points generated successfully!")
print(loyalty_data.head())
print("\nTotal loyalty records:", len(loyalty_data))

print("\nCombining engagement datasets...")

engagement = email_data.merge(
    app_data,
    on="customer_id",
    how="inner"
)

engagement = engagement.merge(
    loyalty_data,
    on="customer_id",
    how="inner"
)

print("\nCombined engagement dataset:")
print(engagement.head())

print("\nTotal engagement records:", len(engagement))

# Save engagement dataset
engagement.to_csv(
    DATA_DIR / "engagement.csv",
    index=False
)

print("\nEngagement dataset saved successfully!")
print("File: engagement.csv")