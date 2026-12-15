
from pydantic import BaseModel, ConfigDict,  Field


class RankingItem(BaseModel):
    hospital_id: int
    hospital_name: str
    base_eta_min: float
    effective_confidence: float
    redirect_penalty_min: float
    expected_time_min: float
    rank: int


class RouteLeg(BaseModel):
    destination_hospital_id: int
    eta_min: float


class RouteResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    decision: str
    destination_hospital_id: int | None = None
    eta_min: float | None = None
    leg_1: RouteLeg | None = None
    leg_2: dict | None = None


class TriggerResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    decision: str
    reason: str


class RoutingEvaluationResponse(BaseModel):
    trigger: TriggerResponse
    route: RouteResponse | None
    ranking: list[RankingItem]
    rejections: list[dict]
    eligible_definitive_hospital_ids: list[int]
    eligible_stabilization_hospital_ids: list[int]
    direct_bypass_alternative: dict | None = None


class RouteETAInput(BaseModel):
    source_hospital_id: int
    destination_hospital_id: int
    eta_min: float = Field(ge=0)


class RoutingEvaluationRequest(BaseModel):
    incident_id: int = Field(gt=0)

    # Hospital ID -> ETA from incident in minutes.
    eta_from_origin: dict[str, float]

    # Inter-hospital travel times.
    eta_between_origin: list[RouteETAInput] = Field(
        default_factory=list
    )

    # Stabilizer ID -> definitive hospital ID -> ETA.
    eta_from_stabilizer: dict[str, dict[str, float]] = Field(
        default_factory=dict
    )

    # Stabilizer ID -> inter-hospital ETA records.
    eta_between_from_stabilizer: dict[
        str, list[RouteETAInput]
    ] = Field(default_factory=dict)
