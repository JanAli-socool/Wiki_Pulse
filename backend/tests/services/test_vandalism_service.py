import time

from domain.models import (
    EditEvent,
    EditType,
    HeuristicResult,
    LengthChange,
    RevisionInfo,
    User,
    VandalismVerdict,
    VerdictType,
    Wiki,
)
from services.vandalism_service import VandalismService


class FakeLLM:
    def __init__(self, verdict: VandalismVerdict):
        self.verdict = verdict
        self.flag_calls: list[tuple[EditEvent, HeuristicResult]] = []

    async def summarize(self, context) -> str:
        return "summary"

    async def flag_vandalism(
        self, edit: EditEvent, heuristics: HeuristicResult
    ) -> VandalismVerdict:
        self.flag_calls.append((edit, heuristics))
        return self.verdict


def create_edit(
    *,
    name: str = "ExampleEditor",
    comment: str = "Clarified wording",
    old_length: int = 100,
    new_length: int = 120,
    revision_id: int = 42,
) -> EditEvent:
    return EditEvent(
        id=1,
        type=EditType.EDIT,
        title="Example page",
        wiki=Wiki.ENWIKI,
        user=User(name=name),
        comment=comment,
        timestamp=time.time(),
        server_url="https://en.wikipedia.org",
        length=LengthChange(old=old_length, new=new_length),
        revision=RevisionInfo(old=revision_id - 1, new=revision_id),
    )


async def test_clean_edit_skips_llm():
    llm = FakeLLM(
        VandalismVerdict(
            verdict=VerdictType.VANDALISM,
            confidence=0.9,
            reason="should not be called",
        )
    )
    service = VandalismService(llm_port=llm)

    verdict = await service.evaluate(create_edit())

    assert verdict.verdict == VerdictType.CLEAN
    assert llm.flag_calls == []


async def test_high_confidence_heuristic_skips_llm():
    llm = FakeLLM(
        VandalismVerdict(
            verdict=VerdictType.CLEAN,
            confidence=0.9,
            reason="should not be called",
        )
    )
    service = VandalismService(llm_port=llm)

    verdict = await service.evaluate(create_edit(old_length=1000, new_length=50))

    assert verdict.verdict == VerdictType.SUSPICIOUS
    assert "mass_deletion" in verdict.heuristic_flags
    assert llm.flag_calls == []


async def test_ambiguous_edit_uses_llm_and_caches_verdict():
    llm_verdict = VandalismVerdict(
        verdict=VerdictType.VANDALISM,
        confidence=0.75,
        reason="Bot account removing sourced content",
        llm_reason="Bot account removing sourced content",
    )
    llm = FakeLLM(llm_verdict)
    service = VandalismService(llm_port=llm)
    edit = create_edit(name="MaintenanceBot", revision_id=77)

    first = await service.evaluate(edit)
    second = await service.evaluate(edit)

    assert first.verdict == VerdictType.VANDALISM
    assert first.revision_id == 77
    assert first.heuristic_flags == ["bot_username"]
    assert first.llm_reason == "Bot account removing sourced content"
    assert second is first
    assert len(llm.flag_calls) == 1
