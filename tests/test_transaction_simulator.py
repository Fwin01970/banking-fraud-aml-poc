
from decimal import Decimal
from pathlib import Path
import csv

from ingestion.simulator import EVENT_FIELDS

import pytest

from ingestion.simulator import read_transaction_events
from shared.contracts import TransactionEvent


DATASET_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "generated"
    / "transactions.csv"
)


def test_simulator_reads_all_generated_transactions():
    events = list(read_transaction_events(DATASET_PATH))

    assert len(events) == 5009


def test_simulator_returns_transaction_event_objects():
    events = read_transaction_events(DATASET_PATH)

    first_event = next(events)

    assert isinstance(first_event, TransactionEvent)


def test_simulator_converts_amount_to_decimal():
    events = read_transaction_events(DATASET_PATH)

    first_event = next(events)

    assert isinstance(first_event.amount, Decimal)


def test_simulator_preserves_inr_currency():
    events = read_transaction_events(DATASET_PATH)

    first_event = next(events)

    assert first_event.currency == "INR"


def test_simulator_rejects_missing_csv_file():
    with pytest.raises(FileNotFoundError):
        list(read_transaction_events("missing_transactions.csv"))
def test_simulator_rejects_invalid_transaction_amount(tmp_path):
    csv_path = tmp_path / "invalid_transactions.csv"

    invalid_transaction = {
        "schema_version": "transaction-event.v1",
        "transaction_id": "TXN-INVALID-001",
        "customer_id": "CUST-001",
        "account_id": "ACC-001",
        "occurred_at": "2026-12-20T10:00:00Z",
        "amount": "ABC",
        "currency": "INR",
        "channel": "MOBILE",
        "merchant_category": "GROCERY",
        "country_code": "IN",
        "device_id": "DEVICE-001",
    }

    with csv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=EVENT_FIELDS)
        writer.writeheader()
        writer.writerow(invalid_transaction)

    with pytest.raises(ValueError, match="CSV row 2"):
        list(read_transaction_events(csv_path))