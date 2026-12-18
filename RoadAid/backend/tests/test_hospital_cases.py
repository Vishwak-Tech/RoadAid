
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import AuditLog, Hospital, HospitalCase

from unittest.mock import AsyncMock
from app.websocket.manager import manager


@pytest.fixture
def api_environment():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as client:
        yield client, TestingSessionLocal

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def create_hospital(db, code="TEST-001"):
    now = datetime.now(timezone.utc)

    hospital = Hospital(
        hospital_code=code,
        name=f"Hospital {code}",
        address="Test Location",
        latitude=17.40,
        longitude=78.50,
        trauma_level="Prototype Level I",
        capabilities={"basic_resuscitation": True},
        available_trauma_beds=5,
        available_er_bays=2,
        is_diverted=False,
        beds_updated_at=now,
        capabilities_updated_at=now,
        diversion_updated_at=now,
    )

    db.add(hospital)
    db.commit()
    db.refresh(hospital)
    return hospital


def create_incident(client):
    response = client.post(
        "/api/v1/incidents",
        json={
            "latitude": 17.385,
            "longitude": 78.4867,
            "breathing": True,
            "heavy_bleeding": False,
        },
    )

    assert response.status_code == 201
    return response.json()["id"]


def create_hospital_case(db, hospital_id, incident_id):
    case = HospitalCase(
        hospital_id=hospital_id,
        incident_id=incident_id,
        case_role="DEFINITIVE",
        status="PENDING",
    )

    db.add(case)
    db.commit()
    db.refresh(case)
    return case


def test_list_hospital_cases(api_environment):
    client, TestingSessionLocal = api_environment
    incident_id = create_incident(client)

    with TestingSessionLocal() as db:
        hospital = create_hospital(db)
        create_hospital_case(db, hospital.id, incident_id)
        hospital_id = hospital.id

    response = client.get(
        f"/api/v1/hospitals/{hospital_id}/cases"
    )

    assert response.status_code == 200
    cases = response.json()

    assert len(cases) == 1
    assert cases[0]["incident_id"] == incident_id
    assert cases[0]["hospital_id"] == hospital_id
    assert cases[0]["status"] == "PENDING"


def test_list_cases_returns_404_for_missing_hospital(api_environment):
    client, _ = api_environment

    response = client.get("/api/v1/hospitals/999/cases")

    assert response.status_code == 404


@pytest.mark.parametrize("decision", ["ACCEPTED", "DIVERTED"])
def test_hospital_can_decide_pending_case(api_environment, decision):
    client, TestingSessionLocal = api_environment
    incident_id = create_incident(client)

    with TestingSessionLocal() as db:
        hospital = create_hospital(db)
        case = create_hospital_case(db, hospital.id, incident_id)
        hospital_id = hospital.id
        case_id = case.id

    response = client.post(
        f"/api/v1/hospitals/{hospital_id}/cases/{case_id}/decision",
        json={"decision": decision},
    )

    assert response.status_code == 200
    assert response.json()["status"] == decision

    with TestingSessionLocal() as db:
        audit = db.scalar(
            select(AuditLog).where(
                AuditLog.event_type == f"HOSPITAL_CASE_{decision}"
            )
        )

        assert audit is not None
        assert audit.incident_id == incident_id
        assert audit.details["hospital_case_id"] == case_id
        assert audit.details["hospital_id"] == hospital_id
        assert audit.details["previous_status"] == "PENDING"
        assert audit.details["new_status"] == decision


def test_hospital_cannot_decide_another_hospitals_case(api_environment):
    client, TestingSessionLocal = api_environment
    incident_id = create_incident(client)

    with TestingSessionLocal() as db:
        first_hospital = create_hospital(db, "TEST-001")
        second_hospital = create_hospital(db, "TEST-002")

        case = create_hospital_case(
            db,
            first_hospital.id,
            incident_id,
        )

        wrong_hospital_id = second_hospital.id
        case_id = case.id

    response = client.post(
        f"/api/v1/hospitals/{wrong_hospital_id}/cases/{case_id}/decision",
        json={"decision": "ACCEPTED"},
    )

    assert response.status_code == 404


def test_repeated_hospital_decision_returns_409(api_environment):
    client, TestingSessionLocal = api_environment
    incident_id = create_incident(client)

    with TestingSessionLocal() as db:
        hospital = create_hospital(db)
        case = create_hospital_case(db, hospital.id, incident_id)
        hospital_id = hospital.id
        case_id = case.id

    url = (
        f"/api/v1/hospitals/{hospital_id}/cases/"
        f"{case_id}/decision"
    )

    first_response = client.post(
        url,
        json={"decision": "ACCEPTED"},
    )

    second_response = client.post(
        url,
        json={"decision": "DIVERTED"},
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409

    with TestingSessionLocal() as db:
        audits = db.scalars(
            select(AuditLog).where(
                AuditLog.incident_id == incident_id
            )
        ).all()

        assert len(audits) == 1


def test_invalid_hospital_decision_returns_422(api_environment):
    client, TestingSessionLocal = api_environment
    incident_id = create_incident(client)

    with TestingSessionLocal() as db:
        hospital = create_hospital(db)
        case = create_hospital_case(db, hospital.id, incident_id)
        hospital_id = hospital.id
        case_id = case.id

    response = client.post(
        f"/api/v1/hospitals/{hospital_id}/cases/{case_id}/decision",
        json={"decision": "MAYBE"},
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "decision",
    ["ACCEPTED", "DIVERTED"],
)
def test_hospital_decision_broadcasts_websocket_event(
    api_environment,
    decision,
):
    client, TestingSessionLocal = api_environment
    incident_id = create_incident(client)

    with TestingSessionLocal() as db:
        hospital = create_hospital(db)
        case = create_hospital_case(
            db,
            hospital.id,
            incident_id,
        )

        hospital_id = hospital.id
        case_id = case.id
        hospital_name = hospital.name
        case_role = case.case_role

    with client.websocket_connect("/ws/dispatcher") as websocket:
        response = client.post(
            f"/api/v1/hospitals/{hospital_id}/cases/{case_id}/decision",
            json={"decision": decision},
        )

        assert response.status_code == 200
        assert response.json()["status"] == decision

        event = websocket.receive_json()

        assert event == {
            "event": f"HOSPITAL_CASE_{decision}",
            "incident_id": incident_id,
            "hospital_id": hospital_id,
            "hospital_name": hospital_name,
            "hospital_case_id": case_id,
            "case_role": case_role,
            "status": decision,
        }


def test_repeated_decision_does_not_broadcast_again(
    api_environment,
    monkeypatch,
):
    client, TestingSessionLocal = api_environment
    incident_id = create_incident(client)

    with TestingSessionLocal() as db:
        hospital = create_hospital(db)
        case = create_hospital_case(
            db,
            hospital.id,
            incident_id,
        )

        hospital_id = hospital.id
        case_id = case.id

    broadcast_mock = AsyncMock()
    monkeypatch.setattr(manager, "broadcast", broadcast_mock)

    url = (
        f"/api/v1/hospitals/{hospital_id}/cases/"
        f"{case_id}/decision"
    )

    first_response = client.post(
        url,
        json={"decision": "ACCEPTED"},
    )

    second_response = client.post(
        url,
        json={"decision": "DIVERTED"},
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409

    # Only the successful decision should broadcast.
    broadcast_mock.assert_awaited_once()

    event = broadcast_mock.await_args.args[0]
    assert event["event"] == "HOSPITAL_CASE_ACCEPTED"
    assert event["status"] == "ACCEPTED"
