
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Hospital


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
    client, TestingSessionLocal = api_environment
    incident_id = create_incident(client)

    now = datetime.now(timezone.utc)

    with TestingSessionLocal() as db:
        db.add(
            Hospital(
                hospital_code="TEST-001",
                name="Synthetic Test Hospital",
                address="Test Location",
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
                is_diverted=False,
                beds_updated_at=now,
                capabilities_updated_at=now,
                diversion_updated_at=now,
            )
        )
        db.commit()

    response = client.post(
        "/api/v1/routing/evaluate",
        json={"incident_id": incident_id},
    )

    assert response.status_code == 200
    data = response.json()

    assert data["trigger"]["decision"] == "ROUTE_DIRECT_DEFINITIVE"
    assert data["route"]["destination_hospital_id"] == 1
    assert data["ranking"][0]["hospital_id"] == 1
    assert data["eta_metadata"]["method"] == "HAVERSINE_FALLBACK"
    assert data["eta_metadata"]["calculations"]["incident->1"]["source"] == (
        "HAVERSINE_FALLBACK"
    )
