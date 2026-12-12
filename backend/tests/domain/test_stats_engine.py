import pytest
import time
from domain.models import EditEvent, EditType, Wiki, User
from services.stats_engine import StatsEngine


def create_edit(title: str = "Test", wiki: Wiki = Wiki.ENWIKI) -> EditEvent:
    return EditEvent(
        id=1,
        type=EditType.EDIT,
        title=title,
        wiki=wiki,
        user=User(name="TestUser"),
        timestamp=time.time(),
        server_url="https://en.wikipedia.org",
    )


def test_record_edit_increments_counter():
    engine = StatsEngine(edits_per_minute_window=60, top_pages_window=300, max_history_minutes=10)
    edit = create_edit()
    engine.record_edit(edit)

    eps = engine.get_edits_per_minute(1)
    assert len(eps) == 1
    assert eps[0].count == 1


def test_edits_per_minute_returns_epoch_seconds():
    engine = StatsEngine(edits_per_minute_window=60, top_pages_window=300, max_history_minutes=10)
    engine.record_edit(create_edit())

    eps = engine.get_edits_per_minute(1)
    current_minute = int(time.time() // 60) * 60

    assert eps[-1].minute in (current_minute, current_minute - 60)
    assert eps[-1].minute % 60 == 0


def test_multiple_edits_same_minute():
    engine = StatsEngine(edits_per_minute_window=60, top_pages_window=300, max_history_minutes=10)
    for _ in range(5):
        engine.record_edit(create_edit())

    eps = engine.get_edits_per_minute(1)
    assert eps[0].count == 5


def test_top_pages_tracking():
    engine = StatsEngine(edits_per_minute_window=60, top_pages_window=300, max_history_minutes=10)
    engine.record_edit(create_edit("Page A", Wiki.ENWIKI))
    engine.record_edit(create_edit("Page A", Wiki.ENWIKI))
    engine.record_edit(create_edit("Page B", Wiki.ENWIKI))

    top = engine.get_top_pages(5, 10)
    assert len(top) == 2
    assert top[0].title == "Page A"
    assert top[0].count == 2
    assert top[1].title == "Page B"
    assert top[1].count == 1


def test_top_pages_respects_window():
    engine = StatsEngine(edits_per_minute_window=60, top_pages_window=1, max_history_minutes=10)
    edit = create_edit("Old Page")
    engine.record_edit(edit)

    import time
    time.sleep(1.1)

    # The old edit should be expired now (window is 1 second)
    # get_top_pages filters by timestamp, so pass window_minutes=1/60 (1 second)
    top = engine.get_top_pages(1/60, 10)
    assert len(top) == 0


def test_subscription_notification():
    engine = StatsEngine(edits_per_minute_window=60, top_pages_window=300, max_history_minutes=10)
    received = []

    def callback(snapshot):
        received.append(snapshot)

    sub = engine.subscribe(callback)
    engine.record_edit(create_edit())

    assert len(received) == 1
    assert received[0].edits_per_minute[-1][1] == 1

    sub.cancel()
    engine.record_edit(create_edit())
    assert len(received) == 1