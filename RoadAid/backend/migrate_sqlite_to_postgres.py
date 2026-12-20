
"""
RoadAid: SQLite to PostgreSQL Migration

Migrates the existing local SQLite database into an empty Neon
PostgreSQL database.

Safety:
- Never modifies the source SQLite database.
- Refuses to migrate if the destination already has tables.
- Creates the schema and migrates records in one transaction.
- Preserves primary keys, foreign keys, JSON values and timestamps.
- Synchronizes PostgreSQL ID sequences.
- Verifies record counts before committing.
"""

import os
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, select, text


# -------------------------------------------------------------------
# Configuration
# -------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
SOURCE_DB = BASE_DIR / "roadaid.db"

load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not configured in backend/.env.")

if not DATABASE_URL.startswith(("postgresql://", "postgresql+")):
    raise RuntimeError("Destination DATABASE_URL must point to PostgreSQL.")


# Import models so all tables are registered in SQLAlchemy metadata.
from app.database import Base  # noqa: E402
from app import models  # noqa: E402, F401


TABLE_ORDER = [
    "hospitals",
    "incidents",
    "hospital_cases",
    "audit_logs",
    "dispatch_approvals",
]


# -------------------------------------------------------------------
# Helpers
# -------------------------------------------------------------------

def validate_source_schema(source_engine):
    """Ensure all expected application tables exist in SQLite."""

    existing_tables = set(inspect(source_engine).get_table_names())
    required_tables = set(TABLE_ORDER)

    missing_tables = required_tables - existing_tables

    if missing_tables:
        raise RuntimeError(
            f"SQLite source is missing tables: {sorted(missing_tables)}"
        )


def get_source_counts(source_engine):
    """Read source record counts."""

    counts = {}

    with source_engine.connect() as connection:
        for table_name in TABLE_ORDER:
            table = Base.metadata.tables[table_name]

            counts[table_name] = connection.execute(
                select(text("COUNT(*)")).select_from(table)
            ).scalar_one()

    return counts


def normalize_row(row, table):
    """
    Convert SQLite rows into dictionaries suitable for PostgreSQL.

    SQLite may return naive datetimes for timezone-aware columns.
    Interpret those existing values as UTC during migration.
    """

    record = dict(row)

    for column in table.columns:
        value = record.get(column.name)

        if (
            value is not None
            and getattr(column.type, "timezone", False)
            and isinstance(value, datetime)
            and value.tzinfo is None
        ):
            record[column.name] = value.replace(tzinfo=timezone.utc)

    return record


def migrate_table(source, destination, table_name):
    """Copy records from one source table into PostgreSQL."""

    table = Base.metadata.tables[table_name]

    rows = source.execute(select(table)).mappings().all()

    if not rows:
        print(f"  {table_name}: 0 records")
        return

    normalized_rows = [
        normalize_row(row, table)
        for row in rows
    ]

    destination.execute(
        table.insert(),
        normalized_rows,
    )

    print(f"  {table_name}: migrated {len(normalized_rows)} records")


def synchronize_id_sequences(destination):
    """Synchronize PostgreSQL ID sequences with migrated primary keys."""

    for table_name in TABLE_ORDER:
        table = Base.metadata.tables[table_name]

        if "id" not in table.columns:
            continue

        sequence = destination.execute(
            text(
                "SELECT pg_get_serial_sequence(:table_name, 'id')"
            ),
            {"table_name": table_name},
        ).scalar_one()

        if not sequence:
            continue

        max_id = destination.execute(
            select(table.c.id).order_by(
                table.c.id.desc()
            ).limit(1)
        ).scalar_one_or_none()

        if max_id is None:
            continue

        destination.execute(
            text("SELECT setval(:sequence, :value, true)"),
            {
                "sequence": sequence,
                "value": max_id,
            },
        )

        print(f"  {table_name}: ID sequence synchronized to {max_id}")


def verify_destination(destination, expected_counts):
    """Verify migrated record counts before transaction commit."""

    print("\nDestination verification:")

    for table_name, expected in expected_counts.items():
        table = Base.metadata.tables[table_name]

        actual = destination.execute(
            select(text("COUNT(*)")).select_from(table)
        ).scalar_one()

        print(f"  {table_name}: {actual}/{expected}")

        if actual != expected:
            raise RuntimeError(
                f"Record count mismatch in {table_name}: "
                f"expected {expected}, got {actual}"
            )


# -------------------------------------------------------------------
# Migration
# -------------------------------------------------------------------

def main():
    if not SOURCE_DB.exists():
        raise FileNotFoundError(
            f"Source SQLite database not found: {SOURCE_DB}"
        )

    source_engine = create_engine(
        f"sqlite:///{SOURCE_DB.as_posix()}",
        connect_args={"check_same_thread": False},
    )

    destination_engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
    )

    try:
        # Validate source before touching the destination.
        validate_source_schema(source_engine)

        expected_counts = get_source_counts(source_engine)

        print("\nRoadAid SQLite → PostgreSQL Migration")
        print("-" * 45)
        print("Source database:", SOURCE_DB.name)
        print("\nSource record counts:")

        for table_name, count in expected_counts.items():
            print(f"  {table_name}: {count}")

        # Refuse to overwrite any existing destination tables.
        existing_tables = inspect(
            destination_engine
        ).get_table_names()

        if existing_tables:
            raise RuntimeError(
                "Destination PostgreSQL database is not empty. "
                f"Existing tables: {existing_tables}. "
                "Migration cancelled to protect existing data."
            )

        print("\nDestination is empty. Starting migration...\n")

        # Schema creation, data insertion, sequence updates and
        # verification are performed within one transaction.
        with destination_engine.begin() as destination:

            Base.metadata.create_all(bind=destination)

            with source_engine.connect() as source:
                for table_name in TABLE_ORDER:
                    migrate_table(
                        source,
                        destination,
                        table_name,
                    )

            print("\nSynchronizing PostgreSQL ID sequences...")
            synchronize_id_sequences(destination)

            verify_destination(
                destination,
                expected_counts,
            )

        # Reaching this point means the transaction committed.
        print("\n" + "=" * 45)
        print("MIGRATION COMPLETED SUCCESSFULLY")
        print("=" * 45)
        print(
            "Total records migrated:",
            sum(expected_counts.values()),
        )
        print("Original SQLite database remains unchanged.")

    except Exception:
        print("\nMigration failed. PostgreSQL transaction rolled back.")
        raise

    finally:
        source_engine.dispose()
        destination_engine.dispose()


if __name__ == "__main__":
    main()
