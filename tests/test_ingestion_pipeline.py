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