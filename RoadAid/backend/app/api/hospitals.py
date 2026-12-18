
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Hospital, HospitalCase, Incident, AuditLog
from app.schemas import (
    HospitalResponse,
    HospitalCaseResponse,
    HospitalCaseDecisionRequest,
)
from app.websocket.manager import manager


router = APIRouter(prefix="/hospitals", tags=["Hospitals"])


@router.get("", response_model=list[HospitalResponse])
def list_hospitals(db: Session = Depends(get_db)):
    statement = select(Hospital).order_by(Hospital.id)
    return db.scalars(statement).all()


@router.get(
    "/{hospital_id}/cases",
    response_model=list[HospitalCaseResponse],
)
def list_hospital_cases(
    hospital_id: int,
    db: Session = Depends(get_db),
):
    hospital = db.get(Hospital, hospital_id)

    if hospital is None:
        raise HTTPException(
            status_code=404,
            detail="Hospital not found.",
        )

    statement = (
        select(HospitalCase)
        .where(HospitalCase.hospital_id == hospital_id)
        .order_by(HospitalCase.created_at.desc())
    )

    return db.scalars(statement).all()


@router.post(
    "/{hospital_id}/cases/{case_id}/decision",
    response_model=HospitalCaseResponse,
)
async def decide_hospital_case(
    hospital_id: int,
    case_id: int,
    payload: HospitalCaseDecisionRequest,
    db: Session = Depends(get_db),
):
    hospital = db.get(Hospital, hospital_id)

    if hospital is None:
        raise HTTPException(
            status_code=404,
            detail="Hospital not found.",
        )

    case = db.scalar(
        select(HospitalCase).where(
            HospitalCase.id == case_id,
            HospitalCase.hospital_id == hospital_id,
        )
    )

    if case is None:
        raise HTTPException(
            status_code=404,
            detail="Hospital case not found.",
        )

    incident = db.get(Incident, case.incident_id)

    if incident is None:
        raise HTTPException(
            status_code=409,
            detail="Associated incident not found.",
        )

    decision = payload.decision

    # Capture values before executing the conditional update.
    case_id_value = case.id
    incident_id = case.incident_id
    case_role = case.case_role
    hospital_name = hospital.name

    try:
        result = db.execute(
            update(HospitalCase)
            .where(
                HospitalCase.id == case_id_value,
                HospitalCase.hospital_id == hospital_id,
                HospitalCase.status == "PENDING",
            )
            .values(status=decision)
        )

        # Exactly one request can transition PENDING to a final decision.
        if result.rowcount != 1:
            db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Case has already been decided.",
            )

        audit = AuditLog(
            incident_id=incident_id,
            event_type=f"HOSPITAL_CASE_{decision}",
            details={
                "hospital_case_id": case_id_value,
                "hospital_id": hospital_id,
                "hospital_name": hospital_name,
                "case_role": case_role,
                "previous_status": "PENDING",
                "new_status": decision,
            },
        )

        db.add(audit)

        # Case update and audit record commit atomically.
        db.commit()

        updated_case = db.get(HospitalCase, case_id_value)

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise

    # Broadcast only after the database transaction succeeds.
    await manager.broadcast({
        "event": f"HOSPITAL_CASE_{decision}",
        "incident_id": incident_id,
        "hospital_id": hospital_id,
        "hospital_name": hospital_name,
        "hospital_case_id": case_id_value,
        "case_role": case_role,
        "status": decision,
    })

    return updated_case
