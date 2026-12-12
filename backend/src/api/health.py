from fastapi import APIRouter
from adapters.ws_adapter import get_ws_adapter

router = APIRouter(prefix="/health", tags=["health"])


@router.get("")
async def health_check():
    ws_adapter = get_ws_adapter()
    return {
        "status": "ok",
        "clients": ws_adapter.get_connection_count() if ws_adapter else 0,
    }