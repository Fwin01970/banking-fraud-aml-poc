
"""Append deterministic A01 AML fixture transactions and relationships."""

import csv
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from data_generation.config import OUTPUT_DIR
from shared.contracts import TransactionEvent


ACCOUNTS_FILE = OUTPUT_DIR / "accounts.csv"
TRANSACTIONS_FILE = OUTPUT_DIR / "transactions.csv"
TRANSFER_DETAILS_FILE = OUTPUT_DIR / "transfer_details.csv"
LABELS_FILE = OUTPUT_DIR / "labels.csv"

BASE_TIME = datetime(2026, 12, 10, 10, 0, tzinfo=timezone.utc)

# POC account mapping. All accounts must exist and be ACTIVE.
ACCOUNT_IDS = {
    "P01_SENDER": "ACC-000126",
    "P01_INTERMEDIARY": "ACC-000125",
    "P01_RECEIVER": "ACC-000011",

    "P02_SENDER": "ACC-000104",
    "P02_INTERMEDIARY": "ACC-000025",
    "P02_RECEIVER_1": "ACC-000087",
    "P02_RECEIVER_2": "ACC-000099",

    "N01_SENDER": "ACC-000039",
    "N01_INTERMEDIARY": "ACC-000095",
    "N01_RECEIVER": "ACC-000053",

    "N02_SENDER": "ACC-000116",
    "N02_INTERMEDIARY": "ACC-000097",
    "N02_RECEIVER": "ACC-000011",
}


def load_accounts():
    with ACCOUNTS_FILE.open(
        "r", newline="", encoding="utf-8"
    ) as file:
        accounts = list(csv.DictReader(file))

    account_map = {
        account["account_id"]: account
        for account in accounts
    }

    for account_id in set(ACCOUNT_IDS.values()):
        account = account_map.get(account_id)

        if account is None:
            raise ValueError(f"Account not found: {account_id}")

        if account["account_status"] != "ACTIVE":
            raise ValueError(f"Account is not ACTIVE: {account_id}")

    return account_map


def build_fixture_rows(account_map):
    definitions = [
        # Positive: 80% transferred within 5 minutes.
        ("A01-P01-01", "A01-P01", "P01_SENDER",
         "P01_INTERMEDIARY", "50000.00", 0),
        ("A01-P01-02", "A01-P01", "P01_INTERMEDIARY",
         "P01_RECEIVER", "40000.00", 5),

        # Positive: 70% transferred within 10 minutes.
        ("A01-P02-01", "A01-P02", "P02_SENDER",
         "P02_INTERMEDIARY", "50000.00", 0),
        ("A01-P02-02", "A01-P02", "P02_INTERMEDIARY",
         "P02_RECEIVER_1", "20000.00", 4),
        ("A01-P02-03", "A01-P02", "P02_INTERMEDIARY",
         "P02_RECEIVER_2", "15000.00", 10),

        # Negative: only 50% transferred within the window.
        ("A01-N01-01", "A01-N01", "N01_SENDER",
         "N01_INTERMEDIARY", "50000.00", 0),
        ("A01-N01-02", "A01-N01", "N01_INTERMEDIARY",
         "N01_RECEIVER", "25000.00", 5),

        # Negative: 80% transferred, but after the 10-minute window.
        ("A01-N02-01", "A01-N02", "N02_SENDER",
         "N02_INTERMEDIARY", "50000.00", 0),
        ("A01-N02-02", "A01-N02", "N02_INTERMEDIARY",
         "N02_RECEIVER", "40000.00", 15),
    ]

    transaction_rows = []
    transfer_rows = []
    label_rows = []

    for suffix, scenario_id, sender_key, receiver_key, amount, minutes in definitions:
        sender_id = ACCOUNT_IDS[sender_key]
        receiver_id = ACCOUNT_IDS[receiver_key]
        sender = account_map[sender_id]

        transaction_id = f"TXN-AML-{suffix}"
        occurred_at = BASE_TIME + timedelta(minutes=minutes)

        event = TransactionEvent.model_validate({
            "schema_version": "transaction-event.v1",
            "transaction_id": transaction_id,
            "customer_id": sender["customer_id"],
            "account_id": sender_id,
            "occurred_at": occurred_at,
            "amount": Decimal(amount),
            "currency": "INR",
            "channel": "ONLINE",
            "merchant_category": "TRANSFER",
            "country_code": "IN",
            "device_id": sender["primary_device_id"],
        })

        transaction_row = event.model_dump(mode="json")
        transaction_row["transaction_status"] = "SUCCESS"
        transaction_row["source_scenario_id"] = scenario_id

        transaction_rows.append(transaction_row)

        transfer_rows.append({
            "transaction_id": transaction_id,
            "sender_account_id": sender_id,
            "receiver_account_id": receiver_id,
            "occurred_at": event.occurred_at.isoformat(),
        })

        # AML suspiciousness is independent of the fraud label.
        label_rows.append({
            "transaction_id": transaction_id,
            "fraud_label": 0,
            "fraud_type": "NONE",
            "scenario_id": "AML_A01_FIXTURE",
            "label_reason": (
                "Dedicated AML A01 test fixture; "
                "not labelled as fraud."
            ),
        })

    return transaction_rows, transfer_rows, label_rows


def append_csv_rows(file_path, rows):
    if not rows:
        return

    with file_path.open(
        "r", newline="", encoding="utf-8"
    ) as file:
        reader = csv.DictReader(file)
        fieldnames = reader.fieldnames
        existing_rows = list(reader)

    if not fieldnames:
        raise ValueError(f"Missing CSV header: {file_path}")

    existing_ids = {
        row["transaction_id"]
        for row in existing_rows
    }

    new_ids = {
        row["transaction_id"]
        for row in rows
    }

    duplicates = existing_ids.intersection(new_ids)
    if duplicates:
        raise ValueError(
            f"Fixture IDs already exist in {file_path.name}: "
            f"{sorted(duplicates)}. Regenerate the baseline dataset first."
        )

    for row in rows:
        missing = set(fieldnames) - set(row)
        if missing:
            raise ValueError(
                f"Missing columns for {file_path.name}: {sorted(missing)}"
            )

    with file_path.open(
        "a", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writerows(rows)


def main():
    account_map = load_accounts()

    transactions, transfers, labels = build_fixture_rows(account_map)

    append_csv_rows(TRANSACTIONS_FILE, transactions)
    append_csv_rows(TRANSFER_DETAILS_FILE, transfers)
    append_csv_rows(LABELS_FILE, labels)

    print("A01 FIXTURE DATA APPENDED")
    print(f"Transactions added: {len(transactions)}")
    print(f"Transfer relationships added: {len(transfers)}")
    print(f"Non-fraud labels added: {len(labels)}")


if __name__ == "__main__":
    main()
