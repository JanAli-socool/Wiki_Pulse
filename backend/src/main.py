import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from api import health, stats, ai, websocket
from adapters.stream_adapter import StreamAdapter
from services.edit_service import EditService, set_edit_service
from services.stats_engine import StatsEngine, set_stats_engine
from services.vandalism_service import VandalismService, set_vandalism_service
from services.pulse_service import PulseService, set_pulse_service
from adapters.llm_adapter import OpenAILLMAdapter
from adapters.ws_adapter import WebSocketAdapter, set_ws_adapter

logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

stream_adapter: StreamAdapter | None = None
edit_service: EditService | None = None
stats_engine: StatsEngine | None = None
ws_adapter: WebSocketAdapter | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global stream_adapter, edit_service, stats_engine, ws_adapter

    logger.info("Starting WikiPulse backend...")

    stats_engine = StatsEngine(
        edits_per_minute_window=settings.stats_edits_per_minute_window,
        top_pages_window=settings.stats_top_pages_window,
        max_history_minutes=settings.stats_max_history_minutes,
    )
    set_stats_engine(stats_engine)

    llm_adapter = OpenAILLMAdapter(
        api_key=settings.openai_api_key,
        model=settings.openai_model,
        timeout=settings.openai_timeout,
        max_retries=settings.openai_max_retries,
    )

    vandalism_service = VandalismService(
        llm_port=llm_adapter,
        cache_ttl=settings.vandalism_cache_ttl,
    )
    set_vandalism_service(vandalism_service)

    pulse_service = PulseService(
        stats_port=stats_engine,
        llm_port=llm_adapter,
        cache_ttl=settings.pulse_cache_ttl,
    )
    set_pulse_service(pulse_service)

    ws_adapter = WebSocketAdapter(
        ping_interval=settings.ws_ping_interval,
        ping_timeout=settings.ws_ping_timeout,
    )
    set_ws_adapter(ws_adapter)

    edit_service = EditService(
        stats_port=stats_engine,
        vandalism_port=vandalism_service,
        ws_port=ws_adapter,
    )
    set_edit_service(edit_service)

    stream_adapter = StreamAdapter(
        stream_url=settings.stream_url,
        user_agent=settings.stream_user_agent,
        reconnect_base_delay=settings.stream_reconnect_base_delay,
        reconnect_max_delay=settings.stream_reconnect_max_delay,
        edit_service=edit_service,
    )

    await stream_adapter.start()

    logger.info("WikiPulse backend started")

    yield

    logger.info("Shutting down WikiPulse backend...")
    if stream_adapter:
        await stream_adapter.stop()
    logger.info("WikiPulse backend stopped")


app = FastAPI(
    title="WikiPulse API",
    description="Live Wikipedia edits dashboard backend",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(stats.router)
app.include_router(ai.router)
app.include_router(websocket.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.ws_host,
        port=settings.ws_port,
        reload=True,
    )