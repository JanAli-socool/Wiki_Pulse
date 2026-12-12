from typing import Protocol
from pydantic import BaseModel
from domain.models import EditEvent, VandalismVerdict, HeuristicResult, PulseSummary


class PulseContext(BaseModel):
    top_pages: list[tuple[str, str, int]]
    recent_edits: list[dict]
    window_minutes: int
    total_edits: int


class LLMPort(Protocol):
    async def summarize(self, context: PulseContext) -> str: ...

    async def flag_vandalism(
        self, edit: EditEvent, heuristics: HeuristicResult
    ) -> VandalismVerdict: ...