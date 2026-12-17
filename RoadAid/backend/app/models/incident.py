
from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Float,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Incident(Base):
    __tablename__ = "incidents"

    __table_args__ = (
        CheckConstraint(
            "latitude >= -90 AND latitude <= 90",
            name="check_incident_latitude",
        ),
        CheckConstraint(
            "longitude >= -180 AND longitude <= 180",
            name="check_incident_longitude",
        ),
        CheckConstraint(
            "patient_count >= 1",
            name="check_patient_count",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    incident_code: Mapped[str] = mapped_column(
        String(40), unique=True, index=True
    )

    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)

    conscious: Mapped[bool | None] = mapped_column(nullable=True)
    breathing: Mapped[bool | None] = mapped_column(nullable=True)

    # Dispatcher confirmation; preserves the original reporter observation.
    breathing_confirmed: Mapped[bool | None] = mapped_column(
        nullable=True,
        default=None,
    )

    breathing_confirmed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
    )

    heavy_bleeding: Mapped[bool | None] = mapped_column(nullable=True)
    suspected_head_injury: Mapped[bool | None] = mapped_column(nullable=True)

    patient_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=1
    )

    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="reported"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
