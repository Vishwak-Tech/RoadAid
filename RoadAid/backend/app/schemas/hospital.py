
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class HospitalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    hospital_code: str
    name: str
    address: str
    latitude: float
    longitude: float
    trauma_level: str
    capabilities: dict[str, bool]
    available_trauma_beds: int
    available_er_bays: int
    is_diverted: bool
    beds_updated_at: datetime
    capabilities_updated_at: datetime
    diversion_updated_at: datetime
