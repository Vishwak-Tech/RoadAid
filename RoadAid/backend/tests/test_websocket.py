
from fastapi.testclient import TestClient

from app.main import app
from app.websocket.manager import manager


def test_dispatcher_websocket_connects_and_disconnects():
    client = TestClient(app)

    with client.websocket_connect("/ws/dispatcher"):
        assert len(manager.active_connections) == 1

    assert len(manager.active_connections) == 0


def test_dispatcher_websocket_receives_broadcast():
    client = TestClient(app)

    with client.websocket_connect("/ws/dispatcher") as websocket:
        event = {
            "event": "HOSPITAL_CASE_ACCEPTED",
            "incident_id": 1,
            "hospital_id": 2,
        }

        # Broadcast from the test's event loop.
        import asyncio

        asyncio.run(manager.broadcast(event))

        received = websocket.receive_json()
        assert received == event
