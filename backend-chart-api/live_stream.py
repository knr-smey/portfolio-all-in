"""
live_stream.py - Pushes new prices to the open charts (Server-Sent Events).

live_feed.py saves a price -> PostgreSQL notifies this process -> the price is
read once and sent to everyone watching that market. So 100 visitors cost the
database the same as one. Without notifications (feed down, market closed) the
price is still checked every 2 seconds, with the same fallbacks as /api/chart/live.
"""
import asyncio
import json
import logging

import psycopg

import config
from live_store import channel
import market_service

log = logging.getLogger("live_stream")

CHECK_SECONDS = 2.0      # the page counts on hearing something this often (useMarketChart.ts)
MAX_VIEWERS = 500        # per process; the page asks every 2 seconds instead when it is refused


class LiveStream:
    def __init__(self):
        self.viewers: dict[str, set[asyncio.Queue]] = {}
        self.changed: dict[str, asyncio.Event] = {}
        self.latest: dict[str, str] = {}
        self.publishers: dict[str, asyncio.Task] = {}
        self.listener: asyncio.Task | None = None

    def is_full(self) -> bool:
        return sum(map(len, self.viewers.values())) >= MAX_VIEWERS

    async def watch(self, symbol: str):
        """The event stream of one visitor."""
        queue: asyncio.Queue = asyncio.Queue(maxsize=1)
        self.viewers.setdefault(symbol, set()).add(queue)
        try:
            self._start(symbol)
            if symbol in self.latest:
                yield self.latest[symbol]
            while True:
                yield await queue.get()
        finally:
            self.viewers[symbol].discard(queue)

    def _start(self, symbol: str) -> None:
        self.changed.setdefault(symbol, asyncio.Event())
        if self.listener is None or self.listener.done():
            self.listener = asyncio.create_task(self._listen())
        if symbol not in self.publishers:
            self.publishers[symbol] = asyncio.create_task(self._publish(symbol))

    async def _publish(self, symbol: str) -> None:
        """Reads the price of one market and sends it out, for as long as someone is watching."""
        changed = self.changed[symbol]
        while self.viewers[symbol]:
            changed.clear()
            try:
                payload = await asyncio.to_thread(market_service.get_live_payload, symbol)
                self._send(symbol, f"data: {json.dumps(payload)}\n\n")
            except Exception as exc:
                log.warning("No live price for %s: %s", symbol, exc)
                await asyncio.sleep(CHECK_SECONDS)
            try:
                await asyncio.wait_for(changed.wait(), CHECK_SECONDS)
            except asyncio.TimeoutError:
                pass
        # No await since the check above, so nobody can have joined in between
        del self.publishers[symbol]
        self.latest.pop(symbol, None)

    def _send(self, symbol: str, event: str) -> None:
        self.latest[symbol] = event
        for queue in self.viewers[symbol]:
            if queue.full():
                queue.get_nowait()       # slow connection: skip the old price, not the new one
            queue.put_nowait(event)

    async def _listen(self) -> None:
        while True:
            try:
                async with await psycopg.AsyncConnection.connect(
                    config.DATABASE_URL, autocommit=True, connect_timeout=5
                ) as conn:
                    await conn.execute(f'LISTEN "{channel()}"')
                    async for message in conn.notifies():
                        if message.payload in self.changed:
                            self.changed[message.payload].set()
            except Exception as exc:
                log.warning("Not listening for new prices (%s); retrying", exc)
            await asyncio.sleep(CHECK_SECONDS)

    async def close(self) -> None:
        tasks = [t for t in (self.listener, *self.publishers.values()) if t]
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
