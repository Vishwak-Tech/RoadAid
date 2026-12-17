
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DispatchApprovalRequest(BaseModel):
    incident_id: int = Field(gt=0)

    evaluation_fingerprint: str = Field(
        min_length=64,
        max_length=64,
        pattern=r"^[a-f0-9]{64}$",
    )

    decision: str = Field(
        pattern=r"^(APPROVED|REJECTED)$",
    )

    remarks: str | None = Field(
        default=None,
        max_length=2000,
    )


class DispatchApprovalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    incident_id: int
    evaluation_fingerprint: str
    decision: str
    remarks: str | None
    created_at: datetime


class DispatchApprovalStatusResponse(BaseModel):
    incident_id: int
    evaluation_fingerprint: str
    status: str
    approval: DispatchApprovalResponse | None = None
