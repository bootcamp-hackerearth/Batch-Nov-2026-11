
from sqlalchemy import text

from database.connection import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT VERSION()"))
        print("MySQL connection successful!")
        print("MySQL version:", result.scalar())

except Exception as error:
    print("Database connection failed:")
    print(error)
