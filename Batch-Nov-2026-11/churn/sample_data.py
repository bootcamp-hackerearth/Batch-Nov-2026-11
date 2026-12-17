"""Shared sample data for local development and main.py demo runs."""

SNAPSHOT_DATE = "2026-11-10"

SAMPLE_CUSTOMERS = [
    {
        "customer_id": "CUST-1001", "name": "Ananya Nair", "value_band": "Platinum",
        "opted_out": False, "email_open_rate_90d": 0.12, "app_sessions_30d": 1, "loyalty_points_balance": 4200,
    },
    {
        "customer_id": "CUST-1002", "name": "Rohan Menon", "value_band": "Gold",
        "opted_out": False, "email_open_rate_90d": 0.20, "app_sessions_30d": 2, "loyalty_points_balance": 1850,
    },
    {
        "customer_id": "CUST-1003", "name": "Meera Krishnan", "value_band": "Silver",
        "opted_out": False, "email_open_rate_90d": 0.15, "app_sessions_30d": 1, "loyalty_points_balance": 620,
    },
    {
        "customer_id": "CUST-1004", "name": "Karthik Varma", "value_band": "Platinum",
        "opted_out": True, "email_open_rate_90d": 0.05, "app_sessions_30d": 0, "loyalty_points_balance": 5100,
    },
    {
        "customer_id": "CUST-1005", "name": "Divya Pillai", "value_band": "Gold",
        "opted_out": False, "email_open_rate_90d": 0.10, "app_sessions_30d": 1, "loyalty_points_balance": 2300,
    },
    {
        "customer_id": "CUST-1006", "name": "Arjun Das", "value_band": "Platinum",
        "opted_out": False, "email_open_rate_90d": 0.18, "app_sessions_30d": 1, "loyalty_points_balance": 3900,
    },
]

SAMPLE_TRANSACTIONS = [
    {"transaction_id": "TXN-01", "customer_id": "CUST-1001", "purchase_date": "2026-07-13", "amount": 24250.0, "is_discounted": False, "category": "Electronics"},
    {"transaction_id": "TXN-02", "customer_id": "CUST-1001", "purchase_date": "2026-08-27", "amount": 24250.0, "is_discounted": True, "category": "Home"},
    # Future transaction (+5 days after SNAPSHOT_DATE) to verify no-leakage (T-02)
    {"transaction_id": "TXN-03", "customer_id": "CUST-1001", "purchase_date": "2026-11-15", "amount": 9999.0, "is_discounted": False, "category": "Fashion"},
    {"transaction_id": "TXN-04", "customer_id": "CUST-1002", "purchase_date": "2026-08-01", "amount": 15000.0, "is_discounted": True, "category": "Fashion"},
    {"transaction_id": "TXN-05", "customer_id": "CUST-1003", "purchase_date": "2026-08-10", "amount": 8000.0, "is_discounted": True, "category": "Grocery"},
    {"transaction_id": "TXN-06", "customer_id": "CUST-1004", "purchase_date": "2026-08-05", "amount": 32000.0, "is_discounted": False, "category": "Electronics"},
    {"transaction_id": "TXN-07", "customer_id": "CUST-1005", "purchase_date": "2026-08-18", "amount": 18500.0, "is_discounted": True, "category": "Beauty"},
    {"transaction_id": "TXN-08", "customer_id": "CUST-1006", "purchase_date": "2026-08-20", "amount": 27000.0, "is_discounted": False, "category": "Electronics"},
]
