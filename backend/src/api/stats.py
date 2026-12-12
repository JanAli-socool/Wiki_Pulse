from fastapi import APIRouter, Query
from services.stats_engine import get_stats_engine

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/edits-per-minute")
async def get_edits_per_minute(
    minutes: int = Query(default=10, ge=1, le=60, description="Number of minutes to return")
):
    stats_engine = get_stats_engine()
    data = stats_engine.get_edits_per_minute(minutes)
    return {"data": data, "window_minutes": minutes}


@router.get("/top-pages")
async def get_top_pages(
    window_minutes: int = Query(default=5, ge=1, le=60, description="Time window in minutes"),
    limit: int = Query(default=10, ge=1, le=50, description="Number of top pages to return"),
):
    stats_engine = get_stats_engine()
    data = stats_engine.get_top_pages(window_minutes, limit)
    return {"data": data, "window_minutes": window_minutes, "limit": limit}