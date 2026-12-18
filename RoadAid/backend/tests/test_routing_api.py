
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Hospital, HospitalCase, Incident


@pytest.fixture
def api_environment():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    testing_session_local = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client, testing_session_local
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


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

    assert response.status_code == 201, response.text
    return response.json()["id"]


def create_hospital(
    db,
    *,
    hospital_code,
    name,
    latitude,
    longitude,
    trauma_level,
    capabilities,
    available_trauma_beds,
    available_er_bays,
):
    now = datetime.now(timezone.utc)

    hospital = Hospital(
        hospital_code=hospital_code,
        name=name,
        address="Test Location",
        latitude=latitude,
        longitude=longitude,
        trauma_level=trauma_level,
        capabilities=capabilities,
        available_trauma_beds=available_trauma_beds,
        available_er_bays=available_er_bays,
        is_diverted=False,
        beds_updated_at=now,
        capabilities_updated_at=now,
        diversion_updated_at=now,
    )

    db.add(hospital)
    db.commit()
    db.refresh(hospital)

    return hospital


def create_definitive_hospital(db):
    return create_hospital(
        db,
        hospital_code="APPROVAL-001",
        name="Approval Test Hospital",
        latitude=17.40,
        longitude=78.50,
        trauma_level="Prototype Level I",
        capabilities={
            "neurosurgery": True,
            "ct_scan": True,
            "basic_resuscitation": True,
        },
        available_trauma_beds=5,
        available_er_bays=2,
    )


def evaluate_route(client, incident_id):
    response = client.post(
        "/api/v1/routing/evaluate",
        json={"incident_id": incident_id},
    )

    assert response.status_code == 200, response.text
    return response.json()


def submit_approval(client, incident_id, evaluation, decision):
    return client.post(
        "/api/v1/routing/approval",
        json={
            "incident_id": incident_id,
            "evaluation_fingerprint": evaluation[
                "evaluation_fingerprint"
            ],
            "decision": decision,
            "remarks": "Integration test",
        },
    )


def get_incident_cases(db, incident_id):
    return db.scalars(
        select(HospitalCase).where(
            HospitalCase.incident_id == incident_id
        )
    ).all()


def test_routing_returns_404_for_missing_incident(api_environment):
    client, _ = api_environment

    response = client.post(
        "/api/v1/routing/evaluate",
        json={"incident_id": 999},
    )

    assert response.status_code == 404


def test_routing_returns_unresolved_when_no_hospitals_exist(
    api_environment,
):
    client, _ = api_environment
    incident_id = create_incident(client)

    response = client.post(
        "/api/v1/routing/evaluate",
        json={"incident_id": incident_id},
    )

    assert response.status_code == 200
    data = response.json()

    assert data["trigger"]["decision"] == (
        "UNRESOLVED_NO_CAPABLE_FACILITY"
    )
    assert data["route"] is None
    assert data["ranking"] == []
    assert data["eta_metadata"]["method"] == "HAVERSINE_FALLBACK"


def test_routing_returns_direct_definitive_decision(api_environment):
    client, testing_session_local = api_environment
    incident_id = create_incident(client)

    with testing_session_local() as db:
        hospital = create_definitive_hospital(db)
        hospital_id = hospital.id

    response = client.post(
        "/api/v1/routing/evaluate",
        json={"incident_id": incident_id},
    )

    assert response.status_code == 200, response.text
    data = response.json()

    assert data["trigger"]["decision"] == "ROUTE_DIRECT_DEFINITIVE"
    assert data["route"]["destination_hospital_id"] == hospital_id
    assert data["ranking"][0]["hospital_id"] == hospital_id
    assert data["eta_metadata"]["method"] == "HAVERSINE_FALLBACK"
    assert data["eta_metadata"]["calculations"][
        f"incident->{hospital_id}"
    ]["source"] == "HAVERSINE_FALLBACK"


def test_approved_direct_route_creates_definitive_case(api_environment):
    client, testing_session_local = api_environment
    incident_id = create_incident(client)

    with testing_session_local() as db:
        hospital = create_definitive_hospital(db)
        hospital_id = hospital.id

    evaluation = evaluate_route(client, incident_id)

    assert evaluation["route"]["destination_hospital_id"] == hospital_id

    response = submit_approval(
        client,
        incident_id,
        evaluation,
        "APPROVED",
    )

    assert response.status_code == 201, response.text

    with testing_session_local() as db:
        cases = get_incident_cases(db, incident_id)

        assert len(cases) == 1
        assert cases[0].hospital_id == hospital_id
        assert cases[0].case_role == "DEFINITIVE"
        assert cases[0].status == "PENDING"


def test_rejected_dispatch_creates_no_hospital_cases(api_environment):
    client, testing_session_local = api_environment
    incident_id = create_incident(client)

    with testing_session_local() as db:
        create_definitive_hospital(db)

    evaluation = evaluate_route(client, incident_id)

    response = submit_approval(
        client,
        incident_id,
        evaluation,
        "REJECTED",
    )

    assert response.status_code == 201, response.text
    assert response.json()["decision"] == "REJECTED"

    with testing_session_local() as db:
        assert get_incident_cases(db, incident_id) == []


def test_repeated_approval_does_not_duplicate_hospital_cases(
    api_environment,
):
    client, testing_session_local = api_environment
    incident_id = create_incident(client)

    with testing_session_local() as db:
        create_definitive_hospital(db)

    evaluation = evaluate_route(client, incident_id)

    first_response = submit_approval(
        client,
        incident_id,
        evaluation,
        "APPROVED",
    )

    second_response = submit_approval(
        client,
        incident_id,
        evaluation,
        "APPROVED",
    )

    assert first_response.status_code == 201, first_response.text
    assert second_response.status_code == 201, second_response.text

    assert first_response.json()["id"] == second_response.json()["id"]

    with testing_session_local() as db:
        cases = get_incident_cases(db, incident_id)
        assert len(cases) == 1


def test_stabilization_first_approval_creates_two_hospital_cases(
    api_environment,
):
    client, testing_session_local = api_environment
    incident_id = create_incident(client)

    with testing_session_local() as db:
        incident = db.get(Incident, incident_id)
        assert incident is not None

        incident.breathing = False

        stabilization_hospital = create_hospital(
            db,
            hospital_code="STAB-001",
            name="Stabilization Test Hospital",
            latitude=17.390,
            longitude=78.490,
            trauma_level="Prototype Level III",
            capabilities={
                "basic_resuscitation": True,
            },
            available_trauma_beds=0,
            available_er_bays=2,
        )

        definitive_hospital = create_hospital(
            db,
            hospital_code="DEF-001",
            name="Definitive Test Hospital",
            latitude=17.800,
            longitude=78.900,
            trauma_level="Prototype Level I",
            capabilities={
                "neurosurgery": True,
                "ct_scan": True,
                "basic_resuscitation": True,
            },
            available_trauma_beds=5,
            available_er_bays=2,
        )

        stabilization_id = stabilization_hospital.id
        definitive_id = definitive_hospital.id

    evaluation = evaluate_route(client, incident_id)

    assert evaluation["trigger"]["decision"] == "ROUTE_STABILIZE_FIRST"

    assert (
        evaluation["route"]["leg_1"]["destination_hospital_id"]
        == stabilization_id
    )

    assert (
        evaluation["route"]["leg_2"]["destination_hospital_id"]
        == definitive_id
    )

    response = submit_approval(
        client,
        incident_id,
        evaluation,
        "APPROVED",
    )

    assert response.status_code == 201, response.text

    with testing_session_local() as db:
        cases = db.scalars(
            select(HospitalCase)
            .where(HospitalCase.incident_id == incident_id)
            .order_by(HospitalCase.id)
        ).all()

        assert len(cases) == 2

        assignments = {
            (case.hospital_id, case.case_role, case.status)
            for case in cases
        }

        assert assignments == {
            (stabilization_id, "STABILIZATION", "PENDING"),
            (definitive_id, "DEFINITIVE", "PENDING"),
        }
