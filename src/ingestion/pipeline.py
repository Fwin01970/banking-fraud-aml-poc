"""Local producer-consumer transaction ingestion pipeline."""

import asyncio
from pathlib import Path

from shared.contracts import TransactionEvent

from ingestion.idempotency import IdempotencyStore
from ingestion.simulator import read_transaction_events
from ingestion.stream import LocalTransactionStream


async def run_ingestion(
    csv_path: str | Path,
    queue_size: int = 100,
) -> dict[str, int]:
    """Publish and consume validated transaction events."""

    events = list(read_transaction_events(csv_path))
    stream = LocalTransactionStream(maxsize=queue_size)
    idempotency_store = IdempotencyStore()

    processed_count = 0
    duplicate_count = 0

    async def consumer() -> None:
        nonlocal processed_count, duplicate_count

        for _ in range(len(events)):
            event: TransactionEvent = await stream.receive()

            try:
                transaction_id = event.transaction_id

                if idempotency_store.is_processed(transaction_id):
                    duplicate_count += 1
                    continue

                # Placeholder for downstream fraud and AML processing.
                if transaction_id:
                    processed_count += 1
                    idempotency_store.mark_processed(transaction_id)

            finally:
                stream.acknowledge()

    consumer_task = asyncio.create_task(consumer())

    try:
        for event in events:
            await stream.publish(event)

        await consumer_task
        await stream.wait_until_processed()

    except Exception:
        if not consumer_task.done():
            consumer_task.cancel()
            await asyncio.gather(
                consumer_task,
                return_exceptions=True,
            )
        raise

    return {
        "total_events": len(events),
        "processed_events": processed_count,
        "duplicate_events": duplicate_count,
        "pending_events": stream.pending_count,
    }