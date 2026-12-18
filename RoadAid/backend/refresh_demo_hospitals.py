
"""Refresh existing synthetic demo-hospital records.

Run from the backend directory:
    python refresh_demo_hospitals.py
"""

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Hospital
from app.seed_demo import load_demo_data, parse_timestamp


def refresh_demo_hospitals():
    records = load_demo_data()
    records_by_code = {
        record["hospital_code"]: record
        for record in records
    }

    # Safety: never update non-demo hospital records.
    if any(
        not code.startswith("DEMO-")
        for code in records_by_code
    ):
        raise ValueError("Refusing to update non-demo records.")

    db = SessionLocal()

    try:
        hospitals = db.scalars(
            select(Hospital).where(
                Hospital.hospital_code.in_(
                    list(records_by_code.keys())
                )
            )
        ).all()

        hospitals_by_code = {
            hospital.hospital_code: hospital
            for hospital in hospitals
        }

        missing_codes = (
            set(records_by_code.keys())
            - set(hospitals_by_code.keys())
        )

        if missing_codes:
            raise RuntimeError(
                "Missing demo hospitals: "
                + ", ".join(sorted(missing_codes))
                + ". No changes committed."
            )

        for code, record in records_by_code.items():
            hospital = hospitals_by_code[code]

            hospital.name = record["name"]
            hospital.address = record["address"]
            hospital.latitude = record["latitude"]
            hospital.longitude = record["longitude"]
            hospital.trauma_level = record["trauma_level"]

            hospital.capabilities = dict(
                record["capabilities"]
            )

            hospital.available_trauma_beds = (
                record["available_trauma_beds"]
            )
            hospital.available_er_bays = (
                record["available_er_bays"]
            )
            hospital.is_diverted = record["is_diverted"]

            hospital.beds_updated_at = parse_timestamp(
                record["beds_updated_at"]
            )
            hospital.capabilities_updated_at = parse_timestamp(
                record["capabilities_updated_at"]
            )
            hospital.diversion_updated_at = parse_timestamp(
                record["diversion_updated_at"]
            )

        db.commit()

        print(
            f"Successfully refreshed {len(records_by_code)} "
            "demo hospitals."
        )

        for code in sorted(records_by_code):
            hospital = hospitals_by_code[code]

            print(
                f"{code} | ID={hospital.id} | "
                f"Beds={hospital.available_trauma_beds} | "
                f"Diverted={hospital.is_diverted} | "
                f"Capabilities updated="
                f"{hospital.capabilities_updated_at}"
            )

        print(
            "Existing hospital IDs and related records preserved."
        )

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    refresh_demo_hospitals()
