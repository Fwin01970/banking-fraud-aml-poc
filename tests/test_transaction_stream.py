
import asyncio
from decimal import Decimal
from datetime import datetime, timezone

import pytest

from ingestion.stream import LocalTransactionStream
from shared.contracts import (
    TransactionChannel,
    TransactionEvent,
    TransactionStatus,
)

def create_test_event() -> TransactionEvent:
    return TransactionEvent(
        transaction_id="TXN-STREAM-001",
        customer_id="CUST-001",
        account_id="ACC-001",
        occurred_at=datetime(2026, 12, 17, 10, 0, tzinfo=timezone.utc),
        amount=Decimal("1500.00"),
        currency="INR",
        transaction_status=TransactionStatus.SUCCESS,
        channel=TransactionChannel.MOBILE,
        merchant_category="GROCERY",
        country_code="IN",
        device_id="DEVICE-001",

    )


def test_stream_rejects_invalid_queue_size():
    with pytest.raises(ValueError, match="greater than zero"):
        LocalTransactionStream(maxsize=0)


@pytest.mark.asyncio
async def test_stream_publishes_and_receives_event():
    stream = LocalTransactionStream()
    event = create_test_event()

    await stream.publish(event)
    received = await stream.receive()

    assert received.transaction_id == event.transaction_id
    assert stream.pending_count == 0

    stream.acknowledge()
    await stream.wait_until_processed()


@pytest.mark.asyncio
async def test_stream_tracks_pending_events():
    stream = LocalTransactionStream()

    await stream.publish(create_test_event())
    await stream.publish(create_test_event())

    assert stream.pending_count == 2

    first = await stream.receive()
    stream.acknowledge()

    assert first.transaction_id == "TXN-STREAM-001"
    assert stream.pending_count == 1


@pytest.mark.asyncio
async def test_stream_waits_until_events_are_acknowledged():
    stream = LocalTransactionStream()

    await stream.publish(create_test_event())

    received = await stream.receive()

    stream.acknowledge()
    await stream.wait_until_processed()

    assert received.transaction_id == "TXN-STREAM-001"
    assert stream.pending_count == 0


@pytest.mark.asyncio
async def test_stream_applies_backpressure_when_queue_is_full():
    stream = LocalTransactionStream(maxsize=1)

    first_event = create_test_event()
    second_event = create_test_event(
    )  # A second event is sufficient to test queue capacity.

    await stream.publish(first_event)

    publish_task = asyncio.create_task(stream.publish(second_event))

    await asyncio.sleep(0)

    assert not publish_task.done()

    received = await stream.receive()
    stream.acknowledge()

    await publish_task

    assert received.transaction_id == first_event.transaction_id
    assert stream.pending_count == 1
