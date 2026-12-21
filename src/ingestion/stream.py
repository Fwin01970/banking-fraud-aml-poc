
"""Local asynchronous transaction event stream for development."""

import asyncio

from shared.contracts import TransactionEvent


class LocalTransactionStream:
    """A bounded in-memory queue for validated transaction events."""

    def __init__(self, maxsize: int = 100) -> None:
        if maxsize <= 0:
            raise ValueError("maxsize must be greater than zero.")

        self._queue: asyncio.Queue[TransactionEvent] = asyncio.Queue(
            maxsize=maxsize
        )

    async def publish(self, event: TransactionEvent) -> None:
        """Publish an event, waiting when the queue is full."""

        await self._queue.put(event)

    async def receive(self) -> TransactionEvent:
        """Receive the next available transaction event."""

        return await self._queue.get()

    def acknowledge(self) -> None:
        """Mark the most recently received event as processed."""

        self._queue.task_done()

    async def wait_until_processed(self) -> None:
        """Wait until all published events have been acknowledged."""

        await self._queue.join()

    @property
    def pending_count(self) -> int:
        """Return the number of events currently waiting in the queue."""

        return self._queue.qsize()
