from typing import Protocol
from domain.models import EditEvent, VandalismVerdict


class VandalismPort(Protocol):
    async def evaluate(self, edit: EditEvent) -> VandalismVerdict: ...