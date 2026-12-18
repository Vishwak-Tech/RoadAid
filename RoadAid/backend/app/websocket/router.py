
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.websocket.manager import manager


router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws/dispatcher")
async def dispatcher_websocket(websocket: WebSocket):
    await manager.connect(websocket)

    try:
        while True:
            # Keep the connection alive and detect disconnected clients.
            await websocket.receive_text()

    except WebSocketDisconnect:
        manager.disconnect(websocket)

    except Exception:
        manager.disconnect(websocket)
        raise
