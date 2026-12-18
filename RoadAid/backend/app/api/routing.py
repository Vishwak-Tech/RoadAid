
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.engine.service import calculate_route
from app.models import (
    Hospital,
    HospitalCase,
    Incident,
    DispatchApproval,
)
from app.schemas import (
    RoutingEvaluationRequest,
    RoutingEvaluationResponse,
    DispatchApprovalRequest,
    DispatchApprovalResponse,
    DispatchApprovalStatusResponse,
)
from app.services.eta import calculate_eta
from app.services.evaluation_fingerprint import (
    generate_evaluation_fingerprint,
)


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
        (source.id, destination.id): get_eta(
            source.id,
            destination.id,
        )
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


def get_hospital_assignments(route):
    """
    Extract hospital assignments from an approved route.

    Direct route:
        DEFINITIVE

    Stabilization-first route:
        STABILIZATION
        DEFINITIVE
    """

    assignments = []

    leg_1 = route.get("leg_1")
    leg_2 = route.get("leg_2")

    if leg_1 is not None and leg_2 is not None:
        stabilization_hospital_id = leg_1.get(
            "destination_hospital_id"
        )

        definitive_hospital_id = leg_2.get(
            "destination_hospital_id"
        )

        if stabilization_hospital_id is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Stabilization hospital is missing from the route.",
            )

        if definitive_hospital_id is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Definitive hospital is missing from the route.",
            )

        assignments.extend([
            (stabilization_hospital_id, "STABILIZATION"),
            (definitive_hospital_id, "DEFINITIVE"),
        ])

    else:
        definitive_hospital_id = route.get(
            "destination_hospital_id"
        )

        if definitive_hospital_id is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Definitive hospital is missing from the route.",
            )

        assignments.append(
            (definitive_hospital_id, "DEFINITIVE")
        )

    return assignments


def create_hospital_cases(
    db: Session,
    incident_id: int,
    assignments: list[tuple[int, str]],
):
    """
    Create missing hospital case assignments.

    Existing assignments are preserved, making retries idempotent.
    """

    hospital_ids = {
        hospital_id
        for hospital_id, _ in assignments
    }

    existing_hospitals = set(
        db.scalars(
            select(Hospital.id).where(
                Hospital.id.in_(hospital_ids)
            )
        ).all()
    )

    missing_hospitals = hospital_ids - existing_hospitals

    if missing_hospitals:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "One or more assigned hospitals no longer exist: "
                f"{sorted(missing_hospitals)}"
            ),
        )

    existing_cases = db.execute(
        select(
            HospitalCase.hospital_id,
            HospitalCase.case_role,
        ).where(
            HospitalCase.incident_id == incident_id,
            HospitalCase.hospital_id.in_(hospital_ids),
        )
    ).all()

    existing_assignments = {
        (hospital_id, case_role)
        for hospital_id, case_role in existing_cases
    }

    for hospital_id, case_role in assignments:
        assignment = (hospital_id, case_role)

        if assignment in existing_assignments:
            continue

        db.add(
            HospitalCase(
                incident_id=incident_id,
                hospital_id=hospital_id,
                case_role=case_role,
                status="PENDING",
            )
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

        result["evaluation_fingerprint"] = generate_evaluation_fingerprint(
            result=result,
            incident=incident,
            hospitals=hospitals,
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


@router.post(
    "/approval",
    response_model=DispatchApprovalResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_dispatch_approval(
    payload: DispatchApprovalRequest,
    db: Session = Depends(get_db),
):
    incident = db.get(Incident, payload.incident_id)

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )

    current_evaluation = evaluate_incident_route(
        RoutingEvaluationRequest(
            incident_id=payload.incident_id
        ),
        db,
    )

    current_fingerprint = current_evaluation.get(
        "evaluation_fingerprint"
    )

    if current_fingerprint != payload.evaluation_fingerprint:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Routing recommendation has changed. "
                "Refresh the evaluation before submitting a decision."
            ),
        )

    route = current_evaluation.get("route") or {}
    trigger = current_evaluation.get("trigger") or {}

    decision = route.get("decision") or trigger.get("decision", "")

    assignments = []

    if payload.decision == "APPROVED":
        if decision.startswith("ESCALATE_"):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    "Escalation recommendations cannot be "
                    "approved as normal routes."
                ),
            )

        assignments = get_hospital_assignments(route)

    # Preserve idempotency for identical dispatcher decisions.
    existing = db.scalar(
        select(DispatchApproval)
        .where(
            DispatchApproval.incident_id == payload.incident_id,
            DispatchApproval.evaluation_fingerprint
            == payload.evaluation_fingerprint,
            DispatchApproval.decision == payload.decision,
        )
        .order_by(DispatchApproval.id.desc())
    )

    try:
        if existing is not None:
            if payload.decision == "APPROVED":
                create_hospital_cases(
                    db=db,
                    incident_id=payload.incident_id,
                    assignments=assignments,
                )
                db.commit()

            return existing

        approval = DispatchApproval(
            incident_id=payload.incident_id,
            evaluation_fingerprint=payload.evaluation_fingerprint,
            decision=payload.decision,
            remarks=payload.remarks,
        )

        db.add(approval)

        if payload.decision == "APPROVED":
            create_hospital_cases(
                db=db,
                incident_id=payload.incident_id,
                assignments=assignments,
            )

        # Approval and hospital assignments are committed atomically.
        db.commit()
        db.refresh(approval)

        return approval

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise


@router.get(
    "/{incident_id}/approval",
    response_model=DispatchApprovalStatusResponse,
)
def get_dispatch_approval_status(
    incident_id: int,
    db: Session = Depends(get_db),
):
    incident = db.get(Incident, incident_id)

    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )

    evaluation = evaluate_incident_route(
        RoutingEvaluationRequest(incident_id=incident_id),
        db,
    )

    fingerprint = evaluation["evaluation_fingerprint"]

    approval = db.scalar(
        select(DispatchApproval)
        .where(
            DispatchApproval.incident_id == incident_id,
            DispatchApproval.evaluation_fingerprint == fingerprint,
        )
        .order_by(DispatchApproval.id.desc())
    )

    return {
        "incident_id": incident_id,
        "evaluation_fingerprint": fingerprint,
        "status": approval.decision if approval else "PENDING_REVIEW",
        "approval": approval,
    }
