
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "roadaid.db"

if not DB_PATH.exists():
    raise FileNotFoundError(f"Database not found: {DB_PATH}")

# Create a separate backup before modifying the database.
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
BACKUP_PATH = DB_PATH.with_name(
    f"roadaid_before_breathing_migration_{timestamp}.db"
)
shutil.copy2(DB_PATH, BACKUP_PATH)

print(f"Database backup created: {BACKUP_PATH.name}")

with sqlite3.connect(DB_PATH) as connection:
    columns = {
        row[1]
        for row in connection.execute(
            "PRAGMA table_info(incidents)"
        ).fetchall()
    }

    if not columns:
        raise RuntimeError("The incidents table was not found.")

    migrations = {
        "breathing_confirmed": (
            "ALTER TABLE incidents "
            "ADD COLUMN breathing_confirmed BOOLEAN NULL"
        ),
        "breathing_confirmed_at": (
            "ALTER TABLE incidents "
            "ADD COLUMN breathing_confirmed_at DATETIME NULL"
        ),
    }

    for column_name, sql in migrations.items():
        if column_name not in columns:
            connection.execute(sql)
            print(f"Added column: {column_name}")
        else:
            print(f"Already exists: {column_name}")

    connection.commit()

print("Breathing confirmation migration completed.")
