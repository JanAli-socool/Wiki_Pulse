import logging
from typing import Optional

from ports.stats_port import StatsPort
from ports.vandalism_port import VandalismPort
from ports.ws_port import WSPort
from domain.models import EditEvent, EditView
from services.stats_engine import StatsEngine

logger = logging.getLogger(__name__)


class EditService:
    def __init__(
        self,
        stats_port: StatsPort,
        vandalism_port: VandalismPort,
        ws_port: WSPort,
    ):
        self.stats_port = stats_port
        self.vandalism_port = vandalism_port
        self.ws_port = ws_port

    async def process_edit(self, edit: EditEvent) -> None:
        try:
            vandalism = await self.vandalism_port.evaluate(edit)

            self.stats_port.record_edit(edit)

            edit_view = EditView.from_edit_event(edit, vandalism)

            await self.ws_port.broadcast_edit(edit_view)

            stats_snapshot = self._get_stats_snapshot()
            await self.ws_port.broadcast_stats(stats_snapshot)

        except Exception as e:
            logger.error(f"Error processing edit {edit.id}: {e}")

    def _get_stats_snapshot(self):
        if isinstance(self.stats_port, StatsEngine):
            return self.stats_port._build_snapshot(
                self.stats_port._current_minute(),
                self.stats_port._current_timestamp(),
            )
        return None


_edit_service_instance: EditService | None = None


def get_edit_service() -> EditService:
    global _edit_service_instance
    if _edit_service_instance is None:
        raise RuntimeError("EditService not initialized")
    return _edit_service_instance


def set_edit_service(service: EditService) -> None:
    global _edit_service_instance
    _edit_service_instance = service