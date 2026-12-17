
from datetime import datetime, timezone

from app.database import SessionLocal
from app.models import Hospital

db = SessionLocal()

try:
    now = datetime.now(timezone.utc)

    hospitals = db.query(Hospital).order_by(Hospital.id).all()

    for hospital in hospitals:
        # Refresh bed telemetry for all demo hospitals.
        hospital.beds_updated_at = now

        # Preserve the intentionally stale capability data
        # of Hospital 5.
        if hospital.id != 5:
            hospital.capabilities_updated_at = now

    db.commit()

    print("Demo hospital telemetry updated successfully.")

    for hospital in hospitals:
        print(
            hospital.id,
            hospital.name,
            hospital.beds_updated_at,
            hospital.capabilities_updated_at,
        )

except Exception:
    db.rollback()
    raise

finally:
    db.close()
