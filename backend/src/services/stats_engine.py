import time
import threading
from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Callable

from ports.stats_port import StatsPort, Subscription
from domain.models import EditEvent, EditsPerMinute, PageEditCount, StatsSnapshot


class StatsEngine(StatsPort):
    def __init__(
        self,
        edits_per_minute_window: int = 60,
        top_pages_window: int = 300,
        max_history_minutes: int = 10,
    ):
        self.edits_per_minute_window = edits_per_minute_window
        self.top_pages_window = top_pages_window
        self.max_history_minutes = max_history_minutes

        self._lock = threading.RLock()
        self._minute_buckets: dict[int, int] = defaultdict(int)
        self._page_edits: dict[tuple[str, str], deque[float]] = defaultdict(deque)
        self._subscriptions: list[Subscription] = []

    def _current_minute(self) -> int:
        return int(time.time() // 60)

    def _current_timestamp(self) -> float:
        return time.time()

    def _cleanup_old_data(self, current_minute: int, current_ts: float) -> None:
        cutoff_minute = current_minute - self.max_history_minutes
        for minute in list(self._minute_buckets.keys()):
            if minute < cutoff_minute:
                del self._minute_buckets[minute]

        cutoff_ts = current_ts - self.top_pages_window
        for key in list(self._page_edits.keys()):
            timestamps = self._page_edits[key]
            while timestamps and timestamps[0] < cutoff_ts:
                timestamps.popleft()
            if not timestamps:
                del self._page_edits[key]

    def record_edit(self, edit: EditEvent) -> None:
        current_minute = self._current_minute()
        current_ts = self._current_timestamp()

        with self._lock:
            self._minute_buckets[current_minute] += 1
            page_key = (edit.title, edit.wiki.value)
            self._page_edits[page_key].append(current_ts)
            self._cleanup_old_data(current_minute, current_ts)

            snapshot = self._build_snapshot(current_minute, current_ts)
            for sub in self._subscriptions:
                sub.notify(snapshot)

    def get_edits_per_minute(self, minutes: int) -> list[EditsPerMinute]:
        current_minute = self._current_minute()
        with self._lock:
            result = []
            for i in range(minutes):
                minute = current_minute - i
                count = self._minute_buckets.get(minute, 0)
                result.append(EditsPerMinute(minute=minute * 60, count=count))
            return list(reversed(result))

    def get_top_pages(self, window_minutes: int, limit: int) -> list[PageEditCount]:
        current_ts = self._current_timestamp()
        cutoff_ts = current_ts - (window_minutes * 60)

        with self._lock:
            page_counts = []
            for (title, wiki), timestamps in self._page_edits.items():
                count = sum(1 for ts in timestamps if ts >= cutoff_ts)
                if count > 0:
                    page_counts.append(PageEditCount(title=title, wiki=wiki, count=count))

            page_counts.sort(key=lambda x: x.count, reverse=True)
            return page_counts[:limit]

    def subscribe(self, callback: Callable[[StatsSnapshot], None]) -> Subscription:
        sub = Subscription(callback)
        with self._lock:
            self._subscriptions.append(sub)
        return sub

    def _build_snapshot(self, current_minute: int, current_ts: float) -> StatsSnapshot:
        edits_per_minute = []
        for i in range(self.max_history_minutes):
            minute = current_minute - i
            count = self._minute_buckets.get(minute, 0)
            edits_per_minute.append((minute * 60, count))
        edits_per_minute.reverse()

        cutoff_ts = current_ts - self.top_pages_window
        page_counts = []
        for (title, wiki), timestamps in self._page_edits.items():
            count = sum(1 for ts in timestamps if ts >= cutoff_ts)
            if count > 0:
                page_counts.append((title, wiki, count))

        page_counts.sort(key=lambda x: x[2], reverse=True)
        top_pages = page_counts[:10]

        return StatsSnapshot(
            edits_per_minute=edits_per_minute,
            top_pages=top_pages,
            timestamp=datetime.fromtimestamp(current_ts),
        )


_stats_engine_instance: StatsEngine | None = None


def get_stats_engine() -> StatsEngine:
    global _stats_engine_instance
    if _stats_engine_instance is None:
        _stats_engine_instance = StatsEngine()
    return _stats_engine_instance


def set_stats_engine(engine: StatsEngine) -> None:
    global _stats_engine_instance
    _stats_engine_instance = engine