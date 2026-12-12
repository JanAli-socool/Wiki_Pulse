import logging
from typing import Optional

from ports.vandalism_port import VandalismPort
from ports.llm_port import LLMPort
from domain.models import EditEvent, VandalismVerdict, HeuristicResult, VerdictType
from domain.vandalism_heuristics import evaluate_heuristics

logger = logging.getLogger(__name__)


class VandalismService(VandalismPort):
    def __init__(
        self,
        llm_port: LLMPort,
        cache_ttl: int = 300,
        heuristic_threshold_high: float = 0.8,
        heuristic_threshold_low: float = 0.3,
    ):
        self.llm_port = llm_port
        self.cache_ttl = cache_ttl
        self.heuristic_threshold_high = heuristic_threshold_high
        self.heuristic_threshold_low = heuristic_threshold_low
        self._cache: dict[int, VandalismVerdict] = {}

    async def evaluate(self, edit: EditEvent) -> VandalismVerdict:
        revision_id = edit.revision.new if edit.revision else None
        if revision_id and revision_id in self._cache:
            return self._cache[revision_id]

        heuristics = evaluate_heuristics(edit)

        if heuristics.confidence >= self.heuristic_threshold_high:
            verdict = VandalismVerdict(
                verdict=VerdictType.VANDALISM if heuristics.confidence > 0.9 else VerdictType.SUSPICIOUS,
                confidence=heuristics.confidence,
                reason=f"Heuristics: {', '.join(heuristics.flags)}",
                heuristic_flags=heuristics.flags,
                revision_id=revision_id,
            )
        elif heuristics.confidence >= self.heuristic_threshold_low:
            verdict = await self.llm_port.flag_vandalism(edit, heuristics)
            verdict.heuristic_flags = heuristics.flags
            verdict.revision_id = revision_id
        else:
            verdict = VandalismVerdict(
                verdict=VerdictType.CLEAN,
                confidence=1.0 - heuristics.confidence,
                reason="No suspicious patterns detected",
                heuristic_flags=heuristics.flags,
                revision_id=revision_id,
            )

        if revision_id:
            self._cache[revision_id] = verdict
            if len(self._cache) > 10000:
                oldest = next(iter(self._cache))
                del self._cache[oldest]

        return verdict


_vandalism_service_instance: VandalismService | None = None


def get_vandalism_service() -> VandalismService:
    global _vandalism_service_instance
    if _vandalism_service_instance is None:
        raise RuntimeError("VandalismService not initialized")
    return _vandalism_service_instance


def set_vandalism_service(service: VandalismService) -> None:
    global _vandalism_service_instance
    _vandalism_service_instance = service