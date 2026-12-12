import asyncio
import logging
from typing import Set

from fastapi import WebSocket
from ports.ws_port import WSPort
from domain.models import EditView, StatsSnapshot

logger = logging.getLogger(__name__)


class WebSocketAdapter(WSPort):
    def __init__(self, ping_interval: float = 20.0, ping_timeout: float = 10.0):
        self._clients: Set[WebSocket] = set()
        self._lock = asyncio.Lock()
        self.ping_interval = ping_interval
        self.ping_timeout = ping_timeout

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._clients.add(websocket)
        logger.info(f"Client connected. Total: {len(self._clients)}")

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            self._clients.discard(websocket)
        logger.info(f"Client disconnected. Total: {len(self._clients)}")

    async def broadcast_edit(self, edit: EditView) -> None:
        message = edit.model_dump(mode="json")
        await self._broadcast({"type": "edit", "data": message})

    async def broadcast_stats(self, stats: StatsSnapshot) -> None:
        message = {
            "edits_per_minute": [[m, c] for m, c in stats.edits_per_minute],
            "top_pages": [[t, w.value, c] for t, w, c in stats.top_pages],
            "timestamp": stats.timestamp.isoformat(),
        }
        await self._broadcast({"type": "stats", "data": message})

    async def _broadcast(self, message: dict) -> None:
        async with self._lock:
            clients = list(self._clients)

        for client in clients:
            try:
                await client.send_json(message)
            except Exception:
                async with self._lock:
                    self._clients.discard(client)

    def get_connection_count(self) -> int:
        return len(self._clients)


_ws_adapter_instance: WebSocketAdapter | None = None


def get_ws_adapter() -> WebSocketAdapter:
    global _ws_adapter_instance
    if _ws_adapter_instance is None:
        _ws_adapter_instance = WebSocketAdapter()
    return _ws_adapter_instance


def set_ws_adapter(adapter: WebSocketAdapter) -> None:
    global _ws_adapter_instance
    _ws_adapter_instance = adapter