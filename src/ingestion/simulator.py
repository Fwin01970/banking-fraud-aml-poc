
"""Read synthetic transaction CSV records as validated transaction events."""

import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterator

from pydantic import ValidationError

from shared.contracts import TransactionEvent


# Only these CSV columns belong to the TransactionEvent contract.
EVENT_FIELDS = (
    "schema_version",
    "transaction_id",
    "customer_id",
    "account_id",
    "occurred_at",
    "amount",
    "currency",
    "channel",
    "merchant_category",
    "country_code",
    "device_id",
)


def read_transaction_events(
    csv_path: str | Path,
) -> Iterator[TransactionEvent]:
    """Read a transaction CSV and yield validated transaction events."""

    file_path = Path(csv_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Transaction CSV not found: {file_path}"
        )

    with file_path.open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)

        if reader.fieldnames is None:
            raise ValueError(
                "Transaction CSV is empty or has no header."
            )

        missing_fields = set(EVENT_FIELDS) - set(reader.fieldnames)

        if missing_fields:
            raise ValueError(
                f"Transaction CSV is missing columns: "
                f"{sorted(missing_fields)}"
            )

        for row_number, row in enumerate(reader, start=2):
            # Exclude CSV metadata from the shared event contract.
            event_data = {
                field: row[field]
                for field in EVENT_FIELDS
            }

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
