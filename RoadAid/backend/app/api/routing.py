
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.engine.service import calculate_route
from app.models import Hospital, Incident
from app.schemas import (
    RoutingEvaluationRequest,
    RoutingEvaluationResponse,
)


router = APIRouter(prefix="/routing", tags=["Routing"])


def _convert_eta_pairs(pairs):
    """Convert ETA records into (source_id, destination_id) keys."""
    return {
        (item.source_hospital_id, item.destination_hospital_id): item.eta_min
        for item in pairs
    }


@router.post(
    "/evaluate",
    response_model=RoutingEvaluationResponse,
)
def evaluate_incident_route(
    payload: RoutingEvaluationRequest,
    db: Session = Depends(get_db),
):
    incident = db.get(Incident, payload.incident_id)

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )

    hospitals = db.scalars(
        select(Hospital).order_by(Hospital.id)
    ).all()

    try:
        eta_from_origin = {
            int(hospital_id): eta
            for hospital_id, eta in payload.eta_from_origin.items()
        }

        eta_between_origin = _convert_eta_pairs(
            payload.eta_between_origin
        )

        eta_from_stabilizer = {
            int(stabilizer_id): {
                int(hospital_id): eta
                for hospital_id, eta in destinations.items()
            }
            for stabilizer_id, destinations
            in payload.eta_from_stabilizer.items()
        }

        eta_between_from_stabilizer = {
            int(stabilizer_id): _convert_eta_pairs(pairs)
            for stabilizer_id, pairs
            in payload.eta_between_from_stabilizer.items()
        }

        result = calculate_route(
            hospitals=hospitals,
            incident=incident,
            eta_from_origin=eta_from_origin,
            eta_between_origin=eta_between_origin,
            eta_from_stabilizer=eta_from_stabilizer,
            eta_between_from_stabilizer=eta_between_from_stabilizer,
        )

        return result

    except (ValueError, KeyError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
