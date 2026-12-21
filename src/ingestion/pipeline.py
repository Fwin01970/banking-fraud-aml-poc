
"""Local producer-consumer transaction ingestion pipeline."""

import asyncio
from collections.abc import Awaitable, Callable
from pathlib import Path

from shared.contracts import TransactionEvent

from ingestion.idempotency import IdempotencyStore
from ingestion.simulator import read_transaction_events
from ingestion.stream import LocalTransactionStream


Processor = Callable[[TransactionEvent], Awaitable[None]]


async def _default_processor(event: TransactionEvent) -> None:
    """Placeholder for downstream fraud and AML processing."""


async def run_ingestion(
    csv_path: str | Path,
    queue_size: int = 100,
    processor: Processor | None = None,
    max_retries: int = 2,
    retry_delay: float = 0.5,
) -> dict:
    """Publish and consume transaction events with retry and DLQ support."""

    if max_retries < 0:
        raise ValueError("max_retries cannot be negative.")

    if retry_delay < 0:
        raise ValueError("retry_delay cannot be negative.")

    events = list(read_transaction_events(csv_path))

    stream = LocalTransactionStream(maxsize=queue_size)
    idempotency_store = IdempotencyStore()

    process_event = processor or _default_processor

    processed_count = 0
    duplicate_count = 0
    retry_count = 0
    failed_count = 0

    dead_letter_events: list[dict] = []

    async def process_with_retry(
        event: TransactionEvent,
    ) -> dict | None:
        nonlocal retry_count

        last_error = None

        for attempt in range(max_retries + 1):
            try:
                await process_event(event)
                return None

            except Exception as exc:
                last_error = exc

                if attempt == max_retries:
                    break

                retry_count += 1

                delay = retry_delay * (2 ** attempt)

                if delay > 0:
                    await asyncio.sleep(delay)

        return {
            "transaction_id": event.transaction_id,
            "event": event.model_dump(mode="json"),
            "attempts": max_retries + 1,
            "error": str(last_error),
        }

    async def consumer() -> None:
        nonlocal processed_count
        nonlocal duplicate_count
        nonlocal failed_count

        for _ in range(len(events)):
            event = await stream.receive()

            try:
                transaction_id = event.transaction_id

                if idempotency_store.is_processed(transaction_id):
                    duplicate_count += 1
                    continue

                failed_record = await process_with_retry(event)

                if failed_record is not None:
                    dead_letter_events.append(failed_record)
                    failed_count += 1

                else:
                    idempotency_store.mark_processed(transaction_id)
                    processed_count += 1

            finally:
                stream.acknowledge()

    async def producer() -> None:
        for event in events:
            await stream.publish(event)

    async with asyncio.TaskGroup() as task_group:
        task_group.create_task(consumer())
        task_group.create_task(producer())

    await stream.wait_until_processed()

    return {
        "total_events": len(events),
        "processed_events": processed_count,
        "duplicate_events": duplicate_count,
        "retry_count": retry_count,
        "failed_events": failed_count,
        "dead_letter_events": dead_letter_events,
        "pending_events": stream.pending_count,
    }
