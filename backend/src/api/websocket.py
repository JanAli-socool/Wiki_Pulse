from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from adapters.ws_adapter import get_ws_adapter

router = APIRouter(prefix="/ws", tags=["websocket"])


@router.websocket("")
async def websocket_endpoint(websocket: WebSocket):
    ws_adapter = get_ws_adapter()
    await ws_adapter.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await ws_adapter.disconnect(websocket)