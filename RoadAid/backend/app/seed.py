
import json
from pathlib import Path

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Hospital

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "hospitals.json"


def validate_hospital(item: dict) -> list[str]:
    errors = []

    required_fields = [
        "hospital_code",
        "name",
        "address",
        "latitude",
        "longitude",
        "trauma_level",
        "capabilities",
        "available_trauma_beds",
        "available_er_bays",
        "is_diverted",
    ]

    for field in required_fields:
        if field not in item:
            errors.append(f"Missing field: {field}")

    if errors:
        return errors

    latitude = item["latitude"]
    longitude = item["longitude"]

    if latitude is None or longitude is None:
        errors.append("Coordinates cannot be null")
    else:
        if not isinstance(latitude, (int, float)) or not -90 <= latitude <= 90:
            errors.append("Invalid latitude")

        if not isinstance(longitude, (int, float)) or not -180 <= longitude <= 180:
            errors.append("Invalid longitude")

    if not isinstance(item["capabilities"], dict):
        errors.append("Capabilities must be a JSON object")

    return errors


def seed_hospitals():
    with DATA_FILE.open("r", encoding="utf-8") as file:
        hospitals = json.load(file)

    if not isinstance(hospitals, list):
        raise ValueError("Hospital seed file must contain a JSON array")

    valid_hospitals = []

    for index, item in enumerate(hospitals):
        errors = validate_hospital(item)

        if errors:
            print(f"Rejected record at index {index}: {errors}")
        else:
            valid_hospitals.append(item)

    inserted = 0
    skipped = 0

    with SessionLocal() as db:
        for item in valid_hospitals:
            existing = db.scalar(
                select(Hospital).where(
                    Hospital.hospital_code == item["hospital_code"]
                )
            )

            if existing:
                skipped += 1
                continue

            db.add(Hospital(**item))
            inserted += 1

        db.commit()

    print(f"Valid records: {len(valid_hospitals)}")
    print(f"Hospital records inserted: {inserted}")
    print(f"Existing records skipped: {skipped}")
    print(f"Hospital records in seed file: {len(hospitals)}")


if __name__ == "__main__":
    seed_hospitals()
