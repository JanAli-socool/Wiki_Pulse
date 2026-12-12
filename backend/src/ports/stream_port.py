from typing import AsyncIterator, Protocol
from domain.models import EditEvent


class RawEvent(dict):
    pass


class StreamPort(Protocol):
    async def start(self) -> None: ...

    async def stop(self) -> None: ...

    async def events(self) -> AsyncIterator[EditEvent]: ...