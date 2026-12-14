
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    Integer,
    JSON,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Hospital(Base):
    __tablename__ = "hospitals"

    __table_args__ = (
        CheckConstraint(
            "latitude >= -90 AND latitude <= 90",
            name="check_hospital_latitude",
        ),
        CheckConstraint(
            "longitude >= -180 AND longitude <= 180",
            name="check_hospital_longitude",
        ),
        CheckConstraint(
            "available_trauma_beds >= 0",
            name="check_trauma_beds",
        ),
        CheckConstraint(
            "available_er_bays >= 0",
            name="check_er_bays",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    hospital_code: Mapped[str] = mapped_column(
        String(30), unique=True, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    address: Mapped[str] = mapped_column(String(300), nullable=False)

    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)

    trauma_level: Mapped[str] = mapped_column(String(30), nullable=False)

    capabilities: Mapped[dict] = mapped_column(JSON, nullable=False)

    available_trauma_beds: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0
    )
    available_er_bays: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0
    )

    is_diverted: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )

    beds_updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    capabilities_updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    diversion_updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
