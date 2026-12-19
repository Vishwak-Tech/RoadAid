
from datetime import datetime, timezone

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Hospital


# Only these synthetic facilities receive fresh capability timestamps.
NORMAL_DEMO_HOSPITALS = {
    "DEMO-HOSP-001",
    "DEMO-HOSP-002",
    "DEMO-HOSP-003",
    "DEMO-HOSP-004",
}

# This facility deliberately retains stale capability information.
STALE_DEMO_HOSPITAL = "DEMO-HOSP-005"


def refresh_demo_hospitals():
    now = datetime.now(timezone.utc)

    with SessionLocal() as db:
        hospitals = db.scalars(
            select(Hospital).order_by(Hospital.hospital_code)
        ).all()

        updated = 0

        for hospital in hospitals:
            if hospital.hospital_code not in (
                NORMAL_DEMO_HOSPITALS | {STALE_DEMO_HOSPITAL}
            ):
                continue

            # Refresh simulated operational telemetry.
            hospital.beds_updated_at = now
            hospital.diversion_updated_at = now

            # Refresh capability timestamps only for normal demo facilities.
            if hospital.hospital_code in NORMAL_DEMO_HOSPITALS:
                hospital.capabilities_updated_at = now

            updated += 1

            print(
                f"{hospital.hospital_code}: "
                f"capabilities={hospital.capabilities_updated_at}, "
                f"beds={hospital.beds_updated_at}, "
                f"diversion={hospital.diversion_updated_at}"
            )

        db.commit()

    print(f"\nRefreshed {updated} synthetic hospital records.")
    print("DEMO-HOSP-005 capability timestamp intentionally preserved.")


if __name__ == "__main__":
    refresh_demo_hospitals()
