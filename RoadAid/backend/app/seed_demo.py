
import json
from datetime import datetime
from pathlib import Path

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Hospital


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "demo_hospitals.json"


def parse_timestamp(value: str) -> datetime:
    """Parse an ISO-8601 timestamp."""
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def load_demo_data() -> list[dict]:
    with DATA_FILE.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list) or not records:
        raise ValueError("Demo hospital data must be a non-empty JSON array.")

    codes = [record.get("hospital_code") for record in records]

    if any(not isinstance(code, str) or not code.strip() for code in codes):
        raise ValueError("Every record must have a valid hospital_code.")

    if len(codes) != len(set(codes)):
        raise ValueError("Duplicate hospital_code values found.")

    for record in records:
        if record.get("capabilities", {}).get("simulation") is not True:
            raise ValueError(
                f"{record['hospital_code']} is not marked as simulated."
            )

    return records


def seed_demo_hospitals() -> None:
    records = load_demo_data()
    db = SessionLocal()

    try:
        existing_hospitals = db.scalars(
            select(Hospital).order_by(Hospital.id)
        ).all()

        # Never mix synthetic fixtures with real hospital records.
        non_demo_records = [
            hospital
            for hospital in existing_hospitals
            if not hospital.hospital_code.startswith("DEMO-")
        ]

        if non_demo_records:
            raise RuntimeError(
                "Database contains non-demo hospitals. "
                "Use a separate demo database before seeding."
            )

        existing_codes = {
            hospital.hospital_code for hospital in existing_hospitals
        }

        inserted = 0
        skipped = 0

        for record in records:
            code = record["hospital_code"]

            if code in existing_codes:
                skipped += 1
                continue

            hospital = Hospital(
                hospital_code=code,
                name=record["name"],
                address=record["address"],
                latitude=record["latitude"],
                longitude=record["longitude"],
                trauma_level=record["trauma_level"],
                capabilities=record["capabilities"],
                available_trauma_beds=record["available_trauma_beds"],
                available_er_bays=record["available_er_bays"],
                is_diverted=record["is_diverted"],
                beds_updated_at=parse_timestamp(record["beds_updated_at"]),
                capabilities_updated_at=parse_timestamp(
                    record["capabilities_updated_at"]
                ),
                diversion_updated_at=parse_timestamp(
                    record["diversion_updated_at"]
                ),
            )

            db.add(hospital)
            inserted += 1

        db.commit()

        # Print database IDs for constructing routing ETA requests.
        hospitals = db.scalars(
            select(Hospital).order_by(Hospital.id)
        ).all()

        print("\nDemo hospital seeding completed.")
        print(f"Inserted: {inserted}")
        print(f"Skipped existing: {skipped}")
        print(f"Total demo hospitals: {len(hospitals)}")
        print("\nHospital code -> database ID")

        for hospital in hospitals:
            print(f"{hospital.hospital_code} -> {hospital.id}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_hospitals()
