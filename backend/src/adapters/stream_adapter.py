import asyncio
import json
import logging
from typing import AsyncIterator

import httpx
from ports.stream_port import StreamPort
from domain.models import EditEvent
from services.edit_service import EditService

logger = logging.getLogger(__name__)


class StreamAdapter(StreamPort):
    def __init__(
        self,
        stream_url: str,
        user_agent: str,
        reconnect_base_delay: float,
        reconnect_max_delay: float,
        edit_service: EditService,
    ):
        self.stream_url = stream_url
        self.user_agent = user_agent
        self.reconnect_base_delay = reconnect_base_delay
        self.reconnect_max_delay = reconnect_max_delay
        self.edit_service = edit_service
        self._client: httpx.AsyncClient | None = None
        self._running = False
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        self._running = True
        self._client = httpx.AsyncClient(
            headers={"User-Agent": self.user_agent},
            timeout=httpx.Timeout(30.0, connect=10.0),
        )
        self._task = asyncio.create_task(self._run())
        logger.info("Stream adapter started")

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        if self._client:
            await self._client.aclose()
        logger.info("Stream adapter stopped")

    async def events(self) -> AsyncIterator[EditEvent]:
        pass

    async def _run(self) -> None:
        delay = self.reconnect_base_delay
        while self._running:
            try:
                await self._connect_and_process()
                delay = self.reconnect_base_delay
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Stream error: {e}, reconnecting in {delay:.1f}s")
                await asyncio.sleep(delay)
                delay = min(delay * 2, self.reconnect_max_delay)

    async def _connect_and_process(self) -> None:
        async with self._client.stream("GET", self.stream_url) as response:
            response.raise_for_status()
            logger.info("Connected to Wikimedia stream")
            async for line in response.aiter_lines():
                if not self._running:
                    break
                if not line.startswith("data:"):
                    continue
                try:
                    raw = json.loads(line[5:])
                    event = EditEvent.from_raw_event(raw)
                    await self.edit_service.process_edit(event)
                except json.JSONDecodeError:
                    continue
                except Exception as e:
                    logger.warning(f"Failed to process event: {e}")