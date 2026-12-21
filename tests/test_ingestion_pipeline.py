import csv
from pathlib import Path

import pytest

from ingestion.pipeline import run_ingestion


DATASET_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "generated"
    / "transactions.csv"
)


@pytest.mark.asyncio
async def test_pipeline_processes_all_generated_transactions():
    result = await run_ingestion(
        csv_path=DATASET_PATH,
        queue_size=100,
    )

    assert result["total_events"] == 5009
    assert result["processed_events"] == 5009
    assert result["pending_events"] == 0


@pytest.mark.asyncio
async def test_pipeline_works_with_small_queue():
    result = await run_ingestion(
        csv_path=DATASET_PATH,
        queue_size=5,
    )

    assert result["total_events"] == 5009
    assert result["processed_events"] == 5009
    assert result["pending_events"] == 0
@pytest.mark.asyncio
async def test_pipeline_skips_duplicate_transactions(tmp_path):
    duplicate_csv = tmp_path / "duplicate_transactions.csv"

    with DATASET_PATH.open(
        "r", encoding="utf-8", newline=""
    ) as source:
        reader = csv.DictReader(source)
        first_transaction = next(reader)
        fieldnames = reader.fieldnames

    with duplicate_csv.open(
        "w", encoding="utf-8", newline=""
    ) as destination:
        writer = csv.DictWriter(
            destination,
            fieldnames=fieldnames,
        )
        writer.writeheader()
        writer.writerow(first_transaction)
        writer.writerow(first_transaction)

    result = await run_ingestion(
        csv_path=duplicate_csv,
        queue_size=5,
    )

    assert result["total_events"] == 2
    assert result["processed_events"] == 1
    assert result["duplicate_events"] == 1
    assert result["pending_events"] == 0
@pytest.mark.asyncio
async def test_pipeline_retries_failed_transaction(tmp_path):
    retry_csv = tmp_path / "retry_transaction.csv"
    attempts = 0

    with DATASET_PATH.open(
        "r", encoding="utf-8", newline=""
    ) as source:
        reader = csv.DictReader(source)
        first_transaction = next(reader)
        fieldnames = reader.fieldnames

    with retry_csv.open(
        "w", encoding="utf-8", newline=""
    ) as destination:
        writer = csv.DictWriter(
            destination,
            fieldnames=fieldnames,
        )
        writer.writeheader()
        writer.writerow(first_transaction)

    async def mock_processor(event):
        nonlocal attempts
        attempts += 1

        if attempts < 3:
            raise RuntimeError("Temporary processing failure")

    result = await run_ingestion(
        csv_path=retry_csv,
        queue_size=5,
        processor=mock_processor,
        max_retries=2,
        retry_delay=0,
    )

    assert attempts == 3
    assert result["total_events"] == 1
    assert result["processed_events"] == 1
    assert result["pending_events"] == 0

@pytest.mark.asyncio
async def test_pipeline_moves_failed_transaction_to_dlq(tmp_path):
    dlq_csv = tmp_path / "dlq_transaction.csv"

    with DATASET_PATH.open(
        "r", encoding="utf-8", newline=""
    ) as source:
        reader = csv.DictReader(source)
        first_transaction = next(reader)
        fieldnames = reader.fieldnames

    with dlq_csv.open(
        "w", encoding="utf-8", newline=""
    ) as destination:
        writer = csv.DictWriter(
            destination,
            fieldnames=fieldnames,
        )
        writer.writeheader()
        writer.writerow(first_transaction)

    attempts = 0

    async def failing_processor(event):
        nonlocal attempts
        attempts += 1
        raise RuntimeError("Permanent processing failure")

    result = await run_ingestion(
        csv_path=dlq_csv,
        queue_size=5,
        processor=failing_processor,
        max_retries=2,
        retry_delay=0,
    )

    assert attempts == 3
    assert result["processed_events"] == 0
    assert result["failed_events"] == 1
    assert len(result["dead_letter_events"]) == 1
    assert result["dead_letter_events"][0]["attempts"] == 3
    assert result["pending_events"] == 0
