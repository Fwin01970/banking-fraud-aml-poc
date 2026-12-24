from ingestion.simulator import EVENT_FIELDS, TRANSFER_FIELDS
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

def test_simulator_enriches_aml_transfer_fixture():
    events = list(read_transaction_events(DATASET_PATH))

    event = next(
        event
        for event in events
        if event.transaction_id == "TXN-AML-A01-P01-01"
    )

    assert event.sender_account_id == "ACC-000126"
    assert event.receiver_account_id == "ACC-000125"
    assert event.transaction_status.value == "SUCCESS"


def test_simulator_leaves_non_transfer_accounts_empty():
    events = read_transaction_events(DATASET_PATH)

    non_transfer = next(
        event
        for event in events
        if event.merchant_category != "TRANSFER"
    )

    assert non_transfer.sender_account_id is None
    assert non_transfer.receiver_account_id is None
    assert non_transfer.transaction_status is not None


def test_simulator_rejects_mismatched_transfer_timestamp(tmp_path):
    transaction_path = tmp_path / "transactions.csv"
    transfer_path = tmp_path / "transfer_details.csv"

    transaction = {
        "schema_version": "transaction-event.v1",
        "transaction_id": "TXN-TEST-001",
        "customer_id": "CUST-001",
        "account_id": "ACC-001",
        "occurred_at": "2026-12-20T10:00:00Z",
        "amount": "1000.00",
        "currency": "INR",
        "transaction_status": "SUCCESS",
        "channel": "MOBILE",
        "merchant_category": "TRANSFER",
        "country_code": "IN",
        "device_id": "DEVICE-001",
    }

    transfer = {
        "transaction_id": "TXN-TEST-001",
        "sender_account_id": "ACC-001",
        "receiver_account_id": "ACC-002",
        "occurred_at": "2026-12-20T10:01:00Z",
    }

    with transaction_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=EVENT_FIELDS)
        writer.writeheader()
        writer.writerow(transaction)

    with transfer_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=TRANSFER_FIELDS)
        writer.writeheader()
        writer.writerow(transfer)

    with pytest.raises(ValueError, match="Transfer timestamp does not match"):
        list(read_transaction_events(transaction_path, transfer_path))
