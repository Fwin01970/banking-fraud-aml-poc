
"""Generate transfer relationship details for AML scenarios."""

import csv
import random

from data_generation.config import OUTPUT_DIR


GENERATION_SEED = 20261222

TRANSACTIONS_FILE = OUTPUT_DIR / "transactions.csv"
ACCOUNTS_FILE = OUTPUT_DIR / "accounts.csv"
TRANSFER_DETAILS_FILE = OUTPUT_DIR / "transfer_details.csv"


def main():
    rng = random.Random(GENERATION_SEED)

    with ACCOUNTS_FILE.open(
        "r", newline="", encoding="utf-8"
    ) as file:
        accounts = list(csv.DictReader(file))

    active_account_ids = sorted(
        account["account_id"]
        for account in accounts
        if account["account_status"] == "ACTIVE"
    )

    with TRANSACTIONS_FILE.open(
        "r", newline="", encoding="utf-8"
    ) as file:
        transactions = list(csv.DictReader(file))

    transfer_transactions = [
        transaction
        for transaction in transactions
        if transaction["merchant_category"] == "TRANSFER"
    ]

    output_rows = []

    for transaction in transfer_transactions:
        sender_account_id = transaction["account_id"]

        possible_receivers = [
            account_id
            for account_id in active_account_ids
            if account_id != sender_account_id
        ]

        if not possible_receivers:
            raise ValueError(
                f"No valid receiver for {transaction['transaction_id']}"
            )

        receiver_account_id = rng.choice(possible_receivers)

        output_rows.append({
            "transaction_id": transaction["transaction_id"],
            "sender_account_id": sender_account_id,
            "receiver_account_id": receiver_account_id,
            "occurred_at": transaction["occurred_at"],
        })

    with TRANSFER_DETAILS_FILE.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        fieldnames = [
            "transaction_id",
            "sender_account_id",
            "receiver_account_id",
            "occurred_at",
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(output_rows)

    print("TRANSFER DETAILS GENERATION COMPLETED")
    print(f"Transfer records: {len(output_rows)}")
    print(f"Active receiver accounts: {len(active_account_ids)}")
    print(f"Output file: {TRANSFER_DETAILS_FILE}")


if __name__ == "__main__":
    main()
