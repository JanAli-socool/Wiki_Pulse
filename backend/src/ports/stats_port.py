from typing import Callable, Protocol
from domain.models import EditEvent, EditsPerMinute, PageEditCount, StatsSnapshot


class Subscription:
    def __init__(self, callback: Callable[[StatsSnapshot], None]):
        self.callback = callback
        self._active = True

    def notify(self, snapshot: StatsSnapshot) -> None:
        if self._active:
            self.callback(snapshot)

    def cancel(self) -> None:
        self._active = False


class StatsPort(Protocol):
    def record_edit(self, edit: EditEvent) -> None: ...

    def get_edits_per_minute(self, minutes: int) -> list[EditsPerMinute]: ...

    def get_top_pages(self, window_minutes: int, limit: int) -> list[PageEditCount]: ...

    def subscribe(self, callback: Callable[[StatsSnapshot], None]) -> Subscription: ...