
"""Generate synthetic banking transactions compatible with TransactionEvent."""

import csv
import random
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

from data_generation.config import (
    GENERATION_SEED,
    OUTPUT_DIR,
    TRANSACTION_COUNT,
    TRANSACTION_PERIOD_END,
    TRANSACTION_PERIOD_START,
)

from shared.contracts import TransactionEvent


CHANNELS = [
    "ATM",
    "BRANCH",
    "MOBILE",
    "ONLINE",
    "POS",
]

CHANNEL_WEIGHTS = [10, 5, 35, 25, 25]

MERCHANT_CATEGORIES = [
    "GROCERY",
    "FUEL",
    "UTILITIES",
    "DINING",
    "TRAVEL",
    "HEALTHCARE",
    "SHOPPING",
    "EDUCATION",
    "CASH_WITHDRAWAL",
    "TRANSFER",
]

TRANSACTION_STATUSES = [
    "SUCCESS",
    "DECLINED",
    "REVERSED",
]


def generate_timestamp(
    account_opening_date: str,
    rng: random.Random,
) -> datetime:
    """Generate a UTC transaction timestamp after account opening."""

    account_date = date.fromisoformat(account_opening_date)
    period_start = date.fromisoformat(TRANSACTION_PERIOD_START)
    period_end = date.fromisoformat(TRANSACTION_PERIOD_END)

    earliest_date = max(account_date, period_start)

    if earliest_date > period_end:
        raise ValueError(
            f"Account opening date {account_date} is after "
            f"transaction period end {period_end}"
        )

    available_days = (period_end - earliest_date).days
    selected_date = earliest_date + timedelta(
        days=rng.randint(0, available_days)
    )

    selected_time = time(
        hour=rng.randint(0, 23),
        minute=rng.randint(0, 59),
        second=rng.randint(0, 59),
    )

    return datetime.combine(
        selected_date,
        selected_time,
        tzinfo=timezone.utc,
    )


def generate_transactions(
    accounts: list[dict],
    count: int = TRANSACTION_COUNT,
    seed: int = GENERATION_SEED,
) -> list[dict]:
    """Generate reproducible synthetic transaction records."""

    rng = random.Random(seed + 2)

    active_accounts = [
        account
        for account in accounts
        if account["account_status"] == "ACTIVE"
    ]

    if not active_accounts:
        raise ValueError("No active accounts available for transactions")

    transactions = []

    for number in range(1, count + 1):
        account = rng.choice(active_accounts)

        minimum_paise = int(account["normal_spending_min"]) * 100
        maximum_paise = int(account["normal_spending_max"]) * 100

        amount_paise = rng.randint(
            minimum_paise,
            maximum_paise,
        )

        amount = Decimal(amount_paise) / Decimal("100")

        occurred_at = generate_timestamp(
            account["account_opening_date"],
            rng,
        )

        channel = rng.choices(
            CHANNELS,
            weights=CHANNEL_WEIGHTS,
            k=1,
        )[0]

        # Build only fields accepted by the shared runtime contract.
        event_payload = {
            "schema_version": "transaction-event.v1",
            "transaction_id": f"TXN-{number:08d}",
            "customer_id": account["customer_id"],
            "account_id": account["account_id"],
            "occurred_at": occurred_at,
            "amount": amount,
            "currency": "INR",
            "channel": channel,
            "merchant_category": rng.choice(
                MERCHANT_CATEGORIES
            ),
            "country_code": "IN",
            "device_id": account["primary_device_id"],
        }

        # Validate every generated event against the existing contract.
        validated_event = TransactionEvent.model_validate(
            event_payload
        )

        # Store the validated runtime fields in JSON-compatible form.
        transaction = validated_event.model_dump(mode="json")

        # These fields are offline dataset metadata only.
        # Do not pass them to TransactionEvent or the runtime API.
        transaction["transaction_status"] = rng.choices(
            TRANSACTION_STATUSES,
            weights=[94, 4, 2],
            k=1,
        )[0]

        transaction["source_scenario_id"] = "BASELINE"

        transactions.append(transaction)

    # Sort chronologically for downstream feature engineering.
    transactions.sort(
        key=lambda row: row["occurred_at"]
    )

    return transactions


def save_transactions(transactions: list[dict]) -> None:
    """Save transactions to CSV."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "transactions.csv"

    fieldnames = [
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
        "transaction_status",
        "source_scenario_id",
    ]

    with output_file.open(
        mode="w",
        newline="",
        encoding="utf-8",
    ) as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(transactions)

    print(f"Transaction records generated: {len(transactions)}")
    print(f"Output file: {output_file}")


def main() -> None:
    """Load accounts, generate transactions and save the dataset."""

    account_file = OUTPUT_DIR / "accounts.csv"

    if not account_file.exists():
        raise FileNotFoundError(
            "accounts.csv not found. Generate accounts first."
        )

    with account_file.open(
        mode="r",
        newline="",
        encoding="utf-8",
    ) as csv_file:
        accounts = list(csv.DictReader(csv_file))

    transactions = generate_transactions(accounts)
    save_transactions(transactions)


if __name__ == "__main__":
    main()
