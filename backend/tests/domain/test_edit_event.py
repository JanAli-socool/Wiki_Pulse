import pytest
from datetime import datetime
from domain.models import EditEvent, EditType, Wiki, User, LengthChange, RevisionInfo


def test_edit_event_from_raw():
    raw = {
        "id": 12345,
        "type": "edit",
        "title": "Test Page",
        "comment": "Test edit",
        "timestamp": 1700000000,
        "user": "TestUser",
        "bot": False,
        "server_url": "https://en.wikipedia.org",
        "length": {"old": 1000, "new": 1100},
        "revision": {"old": 100, "new": 101},
        "namespace": 0,
        "meta": {"request_id": "req-123", "domain": "en.wikipedia.org"},
    }
    event = EditEvent.from_raw_event(raw)

    assert event.id == 12345
    assert event.type == EditType.EDIT
    assert event.title == "Test Page"
    assert event.wiki == Wiki.ENWIKI
    assert event.user.name == "TestUser"
    assert event.user.is_bot is False
    assert event.comment == "Test edit"
    assert event.timestamp == datetime.fromtimestamp(1700000000)
    assert event.length.old == 1000
    assert event.length.new == 1100
    assert event.length.delta == 100
    assert event.revision.old == 100
    assert event.revision.new == 101


def test_edit_event_new_page():
    raw = {
        "id": 12346,
        "type": "new",
        "title": "New Page",
        "comment": "",
        "timestamp": 1700000000,
        "user": "Creator",
        "bot": False,
        "server_url": "https://en.wikipedia.org",
        "length": {"old": 0, "new": 500},
        "revision": {"old": None, "new": 1},
        "namespace": 0,
        "meta": {"domain": "en.wikipedia.org"},
    }
    event = EditEvent.from_raw_event(raw)
    assert event.type == EditType.NEW
    assert event.length.delta == 500


def test_edit_event_millisecond_timestamp():
    raw = {
        "id": 12348,
        "type": "edit",
        "title": "Millisecond Timestamp",
        "timestamp": 1700000000000,
        "user": "TestUser",
        "server_url": "https://en.wikipedia.org",
        "meta": {"domain": "en.wikipedia.org"},
    }
    event = EditEvent.from_raw_event(raw)
    assert event.timestamp == datetime.fromtimestamp(1700000000)


def test_edit_event_deletion_ratio():
    raw = {
        "id": 12347,
        "type": "edit",
        "title": "Deleted Page",
        "timestamp": 1700000000,
        "user": "Vandal",
        "server_url": "https://en.wikipedia.org",
        "length": {"old": 10000, "new": 500},
        "meta": {"domain": "en.wikipedia.org"},
    }
    event = EditEvent.from_raw_event(raw)
    assert event.length.deletion_ratio == 0.95


def test_wiki_from_domain():
    assert Wiki.from_domain("en.wikipedia.org") == Wiki.ENWIKI
    assert Wiki.from_domain("fr.wikipedia.org") == Wiki.FRWIKI
    assert Wiki.from_domain("www.wikidata.org") == Wiki.WIKIDATAWIKI
    assert Wiki.from_domain("unknown.org") == Wiki.ENWIKI