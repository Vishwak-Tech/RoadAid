
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class IncidentCreate(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    # None means the observation is unknown.
    conscious: bool | None = None
    breathing: bool | None = None
    heavy_bleeding: bool | None = None
    suspected_head_injury: bool | None = None

    # Current prototype supports one patient per incident.
    patient_count: int = Field(default=1, ge=1, le=1)

    description: str | None = Field(default=None, max_length=2000)


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_code: str
    latitude: float
    longitude: float
    conscious: bool | None
    breathing: bool | None
    heavy_bleeding: bool | None
    suspected_head_injury: bool | None
    patient_count: int
    description: str | None
    status: str
    created_at: datetime
