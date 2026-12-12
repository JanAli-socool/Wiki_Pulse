import time

from domain.models import EditEvent, EditType, User, Wiki
from ports.llm_port import PulseContext
from services.pulse_service import PulseService
from services.stats_engine import StatsEngine


class FakeLLM:
    def __init__(self):
        self.contexts: list[PulseContext] = []

    async def summarize(self, context: PulseContext) -> str:
        self.contexts.append(context)
        return "Edits are focused on climate and space topics."

    async def flag_vandalism(self, edit, heuristics):
        raise AssertionError("not used by pulse service")


class SpyStatsEngine(StatsEngine):
    def __init__(self):
        super().__init__()
        self.top_page_calls: list[tuple[int, int]] = []
        self.edits_per_minute_calls: list[int] = []

    def get_top_pages(self, window_minutes: int, limit: int):
        self.top_page_calls.append((window_minutes, limit))
        return super().get_top_pages(window_minutes, limit)

    def get_edits_per_minute(self, minutes: int):
        self.edits_per_minute_calls.append(minutes)
        return super().get_edits_per_minute(minutes)


def create_edit(title: str) -> EditEvent:
    return EditEvent(
        id=1,
        type=EditType.EDIT,
        title=title,
        wiki=Wiki.ENWIKI,
        user=User(name="ExampleEditor"),
        timestamp=time.time(),
        server_url="https://en.wikipedia.org",
    )


async def test_pulse_uses_five_minute_window_and_caches_summary():
    stats = SpyStatsEngine()
    llm = FakeLLM()
    service = PulseService(stats_port=stats, llm_port=llm)
    stats.record_edit(create_edit("Climate change"))
    stats.record_edit(create_edit("Climate change"))
    stats.record_edit(create_edit("Mars"))

    first = await service.generate_pulse()
    second = await service.generate_pulse()

    assert first == "Edits are focused on climate and space topics."
    assert second == first
    assert stats.top_page_calls == [(5, 10)]
    assert stats.edits_per_minute_calls == [5]
    assert len(llm.contexts) == 1
    assert llm.contexts[0].window_minutes == 5
    assert llm.contexts[0].total_edits == 3
    assert llm.contexts[0].top_pages[0] == ("Climate change", "enwiki", 2)


async def test_pulse_returns_early_without_recent_edits():
    stats = SpyStatsEngine()
    llm = FakeLLM()
    service = PulseService(stats_port=stats, llm_port=llm)

    result = await service.generate_pulse()

    assert result == "No recent edits to summarize."
    assert llm.contexts == []
    assert stats.top_page_calls == [(5, 10)]
