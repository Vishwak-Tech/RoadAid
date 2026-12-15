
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
from app.services.eta import calculate_eta


router = APIRouter(prefix="/routing", tags=["Routing"])


def build_eta_maps(incident, hospitals):
    """Build ETA maps for all hospitals using the configured fallback."""

    coordinates = {
        "incident": (incident.latitude, incident.longitude),
    }

    coordinates.update({
        hospital.id: (hospital.latitude, hospital.longitude)
        for hospital in hospitals
    })

    eta_metadata = {}

    def get_eta(source_id, destination_id):
        result = calculate_eta(
            source_id=source_id,
            destination_id=destination_id,
            coordinates=coordinates,
        )

        eta_metadata[f"{source_id}->{destination_id}"] = result
        return result["eta_min"]

    eta_from_origin = {
        hospital.id: get_eta("incident", hospital.id)
        for hospital in hospitals
    }

    eta_between_origin = {
        (source.id, destination.id): get_eta(source.id, destination.id)
        for source in hospitals
        for destination in hospitals
        if source.id != destination.id
    }

    eta_from_stabilizer = {}
    eta_between_from_stabilizer = {}

    for stabilizer in hospitals:
        eta_from_stabilizer[stabilizer.id] = {
            hospital.id: get_eta(stabilizer.id, hospital.id)
            for hospital in hospitals
            if hospital.id != stabilizer.id
        }

        eta_between_from_stabilizer[stabilizer.id] = {
            (source.id, destination.id): get_eta(
                source.id,
                destination.id,
            )
            for source in hospitals
            for destination in hospitals
            if source.id != destination.id
        }

    return (
        eta_from_origin,
        eta_between_origin,
        eta_from_stabilizer,
        eta_between_from_stabilizer,
        eta_metadata,
    )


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
        (
            eta_from_origin,
            eta_between_origin,
            eta_from_stabilizer,
            eta_between_from_stabilizer,
            eta_metadata,
        ) = build_eta_maps(incident, hospitals)

        result = calculate_route(
            hospitals=hospitals,
            incident=incident,
            eta_from_origin=eta_from_origin,
            eta_between_origin=eta_between_origin,
            eta_from_stabilizer=eta_from_stabilizer,
            eta_between_from_stabilizer=eta_between_from_stabilizer,
        )

        result["eta_metadata"] = {
            "method": "HAVERSINE_FALLBACK",
            "description": (
                "Approximate travel-time estimates using straight-line "
                "distance, a detour factor, and configured fallback speed. "
                "Not verified road-navigation ETAs."
            ),
            "calculations": eta_metadata,
        }

        return result

    except (ValueError, KeyError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
