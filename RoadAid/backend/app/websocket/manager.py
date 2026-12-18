
import logging

from fastapi import WebSocket


logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manage active WebSocket connections for dispatcher clients."""

    def __init__(self):
        self.active_connections: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self.active_connections.discard(websocket)

    async def broadcast(self, event: dict) -> None:
        """Send an event to all connected clients."""

        disconnected = []

        for connection in list(self.active_connections):
            try:
                await connection.send_json(event)
            except Exception:
                logger.exception("Failed to send WebSocket event.")
                disconnected.append(connection)

        for connection in disconnected:
            self.disconnect(connection)


manager = ConnectionManager()
