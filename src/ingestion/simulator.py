
"""Read and enrich synthetic transaction CSV records as validated events."""

import csv
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterator

from pydantic import ValidationError

from shared.contracts import TransactionEvent


EVENT_FIELDS = (
    "schema_version",
    "transaction_id",
    "customer_id",
    "account_id",
    "occurred_at",
    "amount",
    "currency",
    "transaction_status",
    "channel",
    "merchant_category",
    "country_code",
    "device_id",
)

TRANSFER_FIELDS = (
    "transaction_id",
    "sender_account_id",
    "receiver_account_id",
    "occurred_at",
)


def _parse_utc_timestamp(value: str) -> datetime:
    """Parse a timestamp and normalize it to UTC."""

    timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))

    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("Timestamp must include a timezone.")

    return timestamp.astimezone(timezone.utc)


def _read_transfer_details(
    transfer_path: str | Path,
) -> dict[str, dict[str, str]]:
    """Load transfer mappings indexed by transaction ID."""

    file_path = Path(transfer_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Transfer details CSV not found: {file_path}"
        )

    transfer_details: dict[str, dict[str, str]] = {}

    with file_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        if reader.fieldnames is None:
            raise ValueError(
                "Transfer details CSV is empty or has no header."
            )

        missing_fields = set(TRANSFER_FIELDS) - set(reader.fieldnames)

        if missing_fields:
            raise ValueError(
                "Transfer details CSV is missing columns: "
                f"{sorted(missing_fields)}"
            )

        for row_number, row in enumerate(reader, start=2):
            transaction_id = row["transaction_id"]

            if transaction_id in transfer_details:
                raise ValueError(
                    "Duplicate transfer mapping for transaction "
                    f"{transaction_id} at CSV row {row_number}."
                )

            sender = row["sender_account_id"]
            receiver = row["receiver_account_id"]

            if not sender or not receiver:
                raise ValueError(
                    "Missing sender or receiver account for "
                    f"transaction {transaction_id} at CSV row {row_number}."
                )

            if sender == receiver:
                raise ValueError(
                    "Sender and receiver accounts must differ for "
                    f"transaction {transaction_id}."
                )

            transfer_details[transaction_id] = {
                "sender_account_id": sender,
                "receiver_account_id": receiver,
                "occurred_at": row["occurred_at"],
            }

    return transfer_details


def read_transaction_events(
    csv_path: str | Path,
    transfer_details_path: str | Path | None = None,
) -> Iterator[TransactionEvent]:
    """Read transactions and enrich transfer events with account details."""

    file_path = Path(csv_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Transaction CSV not found: {file_path}"
        )

    default_transfer_path = file_path.parent / "transfer_details.csv"

    if transfer_details_path is not None:
        transfer_path = Path(transfer_details_path)
        transfer_details = _read_transfer_details(transfer_path)
    elif default_transfer_path.exists():
        transfer_details = _read_transfer_details(default_transfer_path)
    else:
        transfer_details = {}

    consumed_transfer_ids: set[str] = set()

    with file_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        if reader.fieldnames is None:
            raise ValueError(
                "Transaction CSV is empty or has no header."
            )

        missing_fields = set(EVENT_FIELDS) - set(reader.fieldnames)

        if missing_fields:
            raise ValueError(
                f"Transaction CSV is missing columns: {sorted(missing_fields)}"
            )

        for row_number, row in enumerate(reader, start=2):
            transaction_id = row["transaction_id"]

            event_data = {
                field: row[field]
                for field in EVENT_FIELDS
            }

            transfer = transfer_details.get(transaction_id)

            if transfer is not None:
                consumed_transfer_ids.add(transaction_id)

                try:
                    transaction_timestamp = _parse_utc_timestamp(
                        row["occurred_at"]
                    )
                    transfer_timestamp = _parse_utc_timestamp(
                        transfer["occurred_at"]
                    )
                except (ValueError, TypeError) as exc:
                    raise ValueError(
                        "Invalid transfer timestamp for transaction "
                        f"{transaction_id}: {exc}"
                    ) from exc

                if transaction_timestamp != transfer_timestamp:
                    raise ValueError(
                        "Transfer timestamp does not match transaction "
                        f"{transaction_id} at CSV row {row_number}."
                    )

                event_data["sender_account_id"] = (
                    transfer["sender_account_id"]
                )
                event_data["receiver_account_id"] = (
                    transfer["receiver_account_id"]
                )

            try:
                event_data["amount"] = Decimal(event_data["amount"])
                yield TransactionEvent.model_validate(event_data)

            except (
                ValidationError,
                ValueError,
                TypeError,
                InvalidOperation,
            ) as exc:
                raise ValueError(
                    f"Invalid transaction at CSV row {row_number}: {exc}"
                ) from exc

    orphaned_ids = sorted(
        set(transfer_details) - consumed_transfer_ids
    )

    if orphaned_ids:
        raise ValueError(
            "Transfer details contain transaction IDs not found in "
            f"transactions CSV: {orphaned_ids[:10]}"
        )
