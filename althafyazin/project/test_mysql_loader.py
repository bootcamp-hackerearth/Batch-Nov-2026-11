
from churn.data.mysql_loader import load_source_data


data = load_source_data()

customers = data["customers"]
transactions = data["transactions"]
emails = data["emails"]
sessions = data["sessions"]
loyalty = data["loyalty"]


print("\n========== MYSQL DATA LOADER TEST ==========")

print("\nCUSTOMERS")
print("Shape:", customers.shape)
print(customers.head())

print("\nTRANSACTIONS")
print("Shape:", transactions.shape)
print(transactions.head())

print("\nEMAIL EVENTS")
print("Shape:", emails.shape)
print(emails.head())

print("\nAPP ACTIVITY")
print("Shape:", sessions.shape)
print(sessions.head())

print("\nLOYALTY")
print("Shape:", loyalty.shape)
print(loyalty.head())

print("\n========== DATE RANGES ==========")

print(
    "First purchase:",
    transactions["purchase_date"].min()
)

print(
    "Last purchase:",
    transactions["purchase_date"].max()
)

print(
    "First email:",
    emails["event_date"].min()
)

print(
    "Last email:",
    emails["event_date"].max()
)

print(
    "First app activity:",
    sessions["session_date"].min()
)

print(
    "Last app activity:",
    sessions["session_date"].max()
)

print("\n========== LOADER TEST COMPLETE ==========")
