import pytest
from domain.models import EditEvent, EditType, Wiki, User, LengthChange
from domain.vandalism_heuristics import evaluate_heuristics


def create_edit(
    title: str = "Test",
    comment: str = "Normal edit",
    length_old: int = 1000,
    length_new: int = 1100,
    user_name: str = "NormalUser",
) -> EditEvent:
    return EditEvent(
        id=1,
        type=EditType.EDIT,
        title=title,
        wiki=Wiki.ENWIKI,
        user=User(name=user_name),
        comment=comment,
        timestamp=1700000000,
        server_url="https://en.wikipedia.org",
        length=LengthChange(old=length_old, new=length_new),
    )


def test_clean_edit():
    edit = create_edit()
    result = evaluate_heuristics(edit)
    assert not result.is_suspicious
    assert result.confidence == 0.0
    assert result.flags == []


def test_mass_deletion():
    edit = create_edit(length_old=10000, length_new=500)
    result = evaluate_heuristics(edit)
    assert result.is_suspicious
    assert "mass_deletion" in result.flags
    assert result.confidence >= 0.8


def test_profanity_in_comment():
    edit = create_edit(comment="This is fuck stupid")
    result = evaluate_heuristics(edit)
    assert result.is_suspicious
    assert "profanity" in result.flags
    assert result.confidence >= 0.8


def test_repetitive_chars():
    edit = create_edit(comment="aaaaaaaaaaaaaaaaaaaa")
    result = evaluate_heuristics(edit)
    assert result.is_suspicious
    assert "repetitive_chars" in result.flags


def test_single_char_edit():
    edit = create_edit(length_old=100, length_new=1)
    result = evaluate_heuristics(edit)
    assert result.is_suspicious
    assert "single_char" in result.flags


def test_bot_username():
    edit = create_edit(user_name="AntiVandalBot")
    result = evaluate_heuristics(edit)
    assert "bot_username" in result.flags


def test_url_spam():
    edit = create_edit(comment="Check out http://site1.com and http://site2.com and http://site3.com")
    result = evaluate_heuristics(edit)
    assert "url_spam" in result.flags


def test_combined_flags():
    edit = create_edit(
        comment="fuck this shit",
        length_old=5000,
        length_new=100,
        user_name="VandalBot",
    )
    result = evaluate_heuristics(edit)
    assert result.is_suspicious
    assert result.confidence >= 0.9
    assert len(result.flags) >= 3