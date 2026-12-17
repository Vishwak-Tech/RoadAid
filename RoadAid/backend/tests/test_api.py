
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Hospital, Incident


@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_incident(client):
    response = client.post(
        "/api/v1/incidents",
        json={
            "latitude": 17.385,
            "longitude": 78.4867,
            "breathing": None,
            "heavy_bleeding": True,
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["incident_code"].startswith("RA-")
    assert data["breathing"] is None
    assert data["heavy_bleeding"] is True
    assert data["status"] == "reported"


def test_get_existing_incident(client):
    create_response = client.post(
        "/api/v1/incidents",
        json={
            "latitude": 17.385,
            "longitude": 78.4867,
        },
    )

    incident_id = create_response.json()["id"]

    response = client.get(f"/api/v1/incidents/{incident_id}")

    assert response.status_code == 200
    assert response.json()["id"] == incident_id

def test_list_incidents_returns_empty_list(client):
    response = client.get("/api/v1/incidents")

    assert response.status_code == 200
    assert response.json() == []


def test_list_incidents_returns_created_incidents(client):
    first_response = client.post(
        "/api/v1/incidents",
        json={
            "latitude": 17.385,
            "longitude": 78.4867,
            "breathing": None,
            "heavy_bleeding": True,
        },
    )

    second_response = client.post(
        "/api/v1/incidents",
        json={
            "latitude": 17.400,
            "longitude": 78.490,
            "breathing": False,
            "heavy_bleeding": False,
        },
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201

    response = client.get("/api/v1/incidents")

    assert response.status_code == 200

    incidents = response.json()

    assert len(incidents) == 2
    assert incidents[0]["id"] == second_response.json()["id"]
    assert incidents[1]["id"] == first_response.json()["id"]

    assert incidents[1]["breathing"] is None
    assert incidents[1]["heavy_bleeding"] is True


def test_get_missing_incident_returns_404(client):
    response = client.get("/api/v1/incidents/9999")

    assert response.status_code == 404


def test_invalid_incident_is_rejected(client):
    response = client.post(
        "/api/v1/incidents",
        json={
            "latitude": 95,
            "longitude": 78.4867,
        },
    )

    assert response.status_code == 422


def test_list_hospitals_returns_empty_list(client):
    response = client.get("/api/v1/hospitals")

    assert response.status_code == 200
    assert response.json() == []
