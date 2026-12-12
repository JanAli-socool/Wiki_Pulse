from fastapi import APIRouter
from services.pulse_service import get_pulse_service

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/pulse")
async def get_pulse_summary():
    pulse_service = get_pulse_service()
    summary = await pulse_service.generate_pulse()
    return {"summary": summary}