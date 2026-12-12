import pytest
from domain.models import VandalismVerdict, VerdictType, HeuristicResult


def test_verdict_is_flagged():
    clean = VandalismVerdict(verdict=VerdictType.CLEAN, confidence=0.9, reason="clean")
    assert not clean.is_flagged

    suspicious = VandalismVerdict(verdict=VerdictType.SUSPICIOUS, confidence=0.6, reason="sus")
    assert suspicious.is_flagged

    vandalism = VandalismVerdict(verdict=VerdictType.VANDALISM, confidence=0.95, reason="vandalism")
    assert vandalism.is_flagged


def test_heuristic_result():
    result = HeuristicResult(is_suspicious=True, confidence=0.8, flags=["mass_deletion", "profanity"])
    assert result.is_suspicious
    assert result.confidence == 0.8
    assert "mass_deletion" in result.flags