
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Incident

from app.schemas import (
    IncidentCreate,
    IncidentResponse,
    BreathingConfirmationRequest,
)


router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.post(
    "",
    response_model=IncidentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_incident(
    payload: IncidentCreate,
    db: Session = Depends(get_db),
):
    incident = Incident(
        incident_code=f"RA-{uuid4().hex[:10].upper()}",
        latitude=payload.latitude,
        longitude=payload.longitude,
        conscious=payload.conscious,
        breathing=payload.breathing,
        heavy_bleeding=payload.heavy_bleeding,
        suspected_head_injury=payload.suspected_head_injury,
        patient_count=payload.patient_count,
        description=payload.description,
        status="reported",
    )

    db.add(incident)
    db.commit()
    db.refresh(incident)

    return incident


@router.get("", response_model=list[IncidentResponse])
def list_incidents(
    db: Session = Depends(get_db),
):
    return (
        db.query(Incident)
        .order_by(Incident.created_at.desc(), Incident.id.desc())
        .all()
    )


@router.post(
    "/{incident_id}/confirm-breathing",
    response_model=IncidentResponse,
)
def confirm_breathing(
    incident_id: int,
    payload: BreathingConfirmationRequest,
    db: Session = Depends(get_db),
):
    incident = db.get(Incident, incident_id)

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )

    # Preserve the original reporter observation.
    incident.breathing_confirmed = payload.breathing
    incident.breathing_confirmed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(incident)

    return incident


@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db),
):
    incident = db.get(Incident, incident_id)

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )

    return incident
