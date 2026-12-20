
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine


# Load the project's .env file.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def get_source_engine():
    """
    Create a SQLAlchemy connection to the raw churn dataset database.
    """

    database_url = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("SOURCE_DB_NAME", "churn_db")
    )

    return create_engine(database_url)


def load_source_data():
    """
    Load the raw churn dataset from MySQL.

    Returns normalized DataFrames that can be used by
    the existing feature engineering functions.
    """

    engine = get_source_engine()

    try:
        # 1. Load customer information
        customers = pd.read_sql(
            """
            SELECT
                customer_id,
                signup_date,
                age_band,
                region,
                marketing_consent
            FROM customer
            """,
            engine
        )

        # 2. Load transactions and category names
        transactions = pd.read_sql(
            """
            SELECT
                o.customer_id,
                o.order_datetime AS purchase_date,
                o.net_amount AS amount,
                CASE
                    WHEN o.discount_pct > 0 THEN 1
                    ELSE 0
                END AS discount_used,
                pc.category_name AS category
            FROM orders o
            JOIN product_category pc
                ON o.category_id = pc.category_id
            """,
            engine
        )

        # 3. Load email events
        emails = pd.read_sql(
            """
            SELECT
                customer_id,
                campaign_month AS event_date,
                opened
            FROM email_event
            """,
            engine
        )

        # 4. Load monthly app activity
        sessions = pd.read_sql(
            """
            SELECT
                customer_id,
                activity_month AS session_date,
                sessions
            FROM app_activity_month
            """,
            engine
        )

        # 5. Load loyalty information
        loyalty = pd.read_sql(
            """
            SELECT
                customer_id,
                updated_on AS record_date,
                points_balance
            FROM loyalty_account
            """,
            engine
        )

        # Convert date columns to pandas datetime.
        customers["signup_date"] = pd.to_datetime(
            customers["signup_date"]
        )

        transactions["purchase_date"] = pd.to_datetime(
            transactions["purchase_date"]
        ).dt.normalize()

        emails["event_date"] = pd.to_datetime(
            emails["event_date"]
        )

        sessions["session_date"] = pd.to_datetime(
            sessions["session_date"]
        )

        loyalty["record_date"] = pd.to_datetime(
            loyalty["record_date"]
        )

        # Convert numerical and boolean fields.
        transactions["amount"] = pd.to_numeric(
            transactions["amount"]
        )

        transactions["discount_used"] = (
            transactions["discount_used"].astype(int)
        )

        emails["opened"] = emails["opened"].astype(int)

        sessions["sessions"] = sessions["sessions"].astype(int)

        # Basic dataset validation.
        if customers.empty:
            raise ValueError("Customer table is empty.")

        if transactions.empty:
            raise ValueError("Orders table is empty.")

        if customers["customer_id"].duplicated().any():
            raise ValueError("Duplicate customer IDs found.")

        if transactions["customer_id"].isna().any():
            raise ValueError("Orders contain missing customer IDs.")

        return {
            "customers": customers,
            "transactions": transactions,
            "emails": emails,
            "sessions": sessions,
            "loyalty": loyalty
        }

    finally:
        engine.dispose()
