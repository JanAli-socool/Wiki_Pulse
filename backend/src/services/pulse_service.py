import logging
import time
from typing import Optional

from ports.stats_port import StatsPort
from ports.llm_port import LLMPort, PulseContext
from domain.models import PulseSummary, EditView
from services.stats_engine import StatsEngine

logger = logging.getLogger(__name__)


class PulseService:
    def __init__(
        self,
        stats_port: StatsPort,
        llm_port: LLMPort,
        cache_ttl: int = 30,
        window_minutes: int = 5,
    ):
        self.stats_port = stats_port
        self.llm_port = llm_port
        self.cache_ttl = cache_ttl
        self.window_minutes = window_minutes
        self._cached_summary: Optional[str] = None
        self._cache_time: float = 0

    async def generate_pulse(self) -> str:
        current_time = time.time()
        if self._cached_summary and (current_time - self._cache_time) < self.cache_ttl:
            return self._cached_summary

        top_pages = self.stats_port.get_top_pages(self.window_minutes, 10)
        if isinstance(self.stats_port, StatsEngine):
            edits_per_minute = self.stats_port.get_edits_per_minute(self.window_minutes)
            total_edits = sum(epm.count for epm in edits_per_minute)
        else:
            total_edits = sum(p.count for p in top_pages)

        if not top_pages:
            return "No recent edits to summarize."

        context = PulseContext(
            top_pages=[(p.title, p.wiki.value, p.count) for p in top_pages],
            recent_edits=[],
            window_minutes=self.window_minutes,
            total_edits=total_edits,
        )

        summary = await self.llm_port.summarize(context)
        self._cached_summary = summary
        self._cache_time = current_time
        return summary


_pulse_service_instance: PulseService | None = None


def get_pulse_service() -> PulseService:
    global _pulse_service_instance
    if _pulse_service_instance is None:
        raise RuntimeError("PulseService not initialized")
    return _pulse_service_instance


def set_pulse_service(service: PulseService) -> None:
    global _pulse_service_instance
    _pulse_service_instance = service