
import json
from pathlib import Path

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Hospital

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "hospitals.json"


def seed_hospitals():
    with DATA_FILE.open("r", encoding="utf-8") as file:
        hospitals = json.load(file)

    with SessionLocal() as db:
        inserted = 0

        for item in hospitals:
            existing = db.scalar(
                select(Hospital).where(
                    Hospital.hospital_code == item["hospital_code"]
                )
            )

            if existing:
                continue

            db.add(Hospital(**item))
            inserted += 1

        db.commit()

    print(f"Hospital records inserted: {inserted}")
    print(f"Hospital records in seed file: {len(hospitals)}")


if __name__ == "__main__":
    seed_hospitals()
