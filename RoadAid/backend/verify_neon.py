
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text


load_dotenv()

database_url = os.getenv("DATABASE_URL")

if not database_url:
    raise RuntimeError("DATABASE_URL is missing.")

engine = create_engine(
    database_url,
    pool_pre_ping=True,
)

tables = [
    "hospitals",
    "incidents",
    "hospital_cases",
    "audit_logs",
    "dispatch_approvals",
]

try:
    with engine.connect() as connection:
        print("\nNeon PostgreSQL verification")
        print("-" * 35)

        for table in tables:
            count = connection.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            ).scalar_one()

            print(f"{table}: {count}")

        unvalidated_fks = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM pg_constraint
                WHERE contype = 'f'
                  AND NOT convalidated
            """)
        ).scalar_one()

        print(f"Unvalidated foreign keys: {unvalidated_fks}")

        print("\nVerification completed.")

finally:
    engine.dispose()
