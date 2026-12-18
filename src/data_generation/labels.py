
"""Generate provisional synthetic fraud labels separately from transactions."""

import csv
import random
from datetime import datetime
from decimal import Decimal

from data_generation.config import (
    FRAUD_LABEL_RATE,
    GENERATION_SEED,
    LEGITIMATE_UNUSUAL_COUNT,
    OUTPUT_DIR,
)


def load_csv(file_path):
    """Read a CSV file and return its rows as dictionaries."""
    with file_path.open("r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def calculate_behavior_signals(transaction, account):
    """Calculate weak synthetic behavior signals for demonstration labels."""

    amount = Decimal(transaction["amount"])
    minimum = Decimal(account["normal_spending_min"])
    maximum = Decimal(account["normal_spending_max"])

    amount_position = (
        float((amount - minimum) / (maximum - minimum))
        if maximum > minimum
        else 0.0
    )

    occurred_at = datetime.fromisoformat(
        transaction["occurred_at"].replace("Z", "+00:00")
    )

    unusual_hour = occurred_at.hour < 5 or occurred_at.hour >= 23
    channel_signal = transaction["channel"] in {"ATM", "ONLINE"}
    merchant_signal = transaction["merchant_category"] in {
        "CASH_WITHDRAWAL",
        "TRANSFER",
    }
    high_amount_position = amount_position >= 0.75

    signals = {
        "amount_position": high_amount_position,
        "unusual_hour": unusual_hour,
        "channel_context": channel_signal,
        "merchant_context": merchant_signal,
    }

    return signals


def generate_labels(
    transactions,
    accounts,
    fraud_rate=FRAUD_LABEL_RATE,
    unusual_count=LEGITIMATE_UNUSUAL_COUNT,
    seed=GENERATION_SEED,
):
    """Generate reproducible provisional labels using multiple signals."""

    if not 0 < fraud_rate < 1:
        raise ValueError("fraud_rate must be between 0 and 1")

    rng = random.Random(seed + 3)

    account_lookup = {
        account["account_id"]: account
        for account in accounts
    }

    transaction_ids = [
        transaction["transaction_id"]
        for transaction in transactions
    ]

    if len(transaction_ids) != len(set(transaction_ids)):
        raise ValueError("Duplicate transaction IDs found")

    scored_candidates = []
    signal_lookup = {}

    for transaction in transactions:
        account = account_lookup.get(transaction["account_id"])

        if account is None:
            raise ValueError(
                f"Account not found: {transaction['account_id']}"
            )

        if account["customer_id"] != transaction["customer_id"]:
            raise ValueError(
                f"Customer/account mismatch: {transaction['transaction_id']}"
            )

        signals = calculate_behavior_signals(transaction, account)
        signal_lookup[transaction["transaction_id"]] = signals

        signal_count = sum(signals.values())

        # Require at least two signals. No single field is sufficient.
        if signal_count >= 2:
            score = (
                sum(signals.values())
                + rng.random() * 0.05
            )

            scored_candidates.append(
                (score, transaction["transaction_id"])
            )

    fraud_count = round(len(transactions) * fraud_rate)

    if len(scored_candidates) < fraud_count:
        raise ValueError(
            f"Not enough multi-signal candidates: "
            f"{len(scored_candidates)} available, "
            f"{fraud_count} required"
        )

    scored_candidates.sort(reverse=True)

    fraud_ids = {
        transaction_id
        for _, transaction_id in scored_candidates[:fraud_count]
    }

    # Select legitimate unusual examples from the remaining transactions.
    unusual_candidates = [
        transaction["transaction_id"]
        for transaction in transactions
        if (
            transaction["transaction_id"] not in fraud_ids
            and sum(
                signal_lookup[transaction["transaction_id"]].values()
            ) >= 1
        )
    ]

    selected_unusual_count = min(
        unusual_count,
        len(unusual_candidates),
    )

    legitimate_unusual_ids = set(
        rng.sample(unusual_candidates, selected_unusual_count)
    )

    labels = []

    for transaction in transactions:
        transaction_id = transaction["transaction_id"]

        if transaction_id in fraud_ids:
            label = {
                "transaction_id": transaction_id,
                "fraud_label": 1,
                "fraud_type": "MULTI_SIGNAL_SYNTHETIC",
                "scenario_id": "PROVISIONAL_MULTI_SIGNAL",
                "label_reason": (
                    "Provisional synthetic label based on multiple "
                    "behavioral signals; pending team review."
                ),
            }

        elif transaction_id in legitimate_unusual_ids:
            label = {
                "transaction_id": transaction_id,
                "fraud_label": 0,
                "fraud_type": "NONE",
                "scenario_id": "LEGITIMATE_UNUSUAL",
                "label_reason": (
                    "Legitimate unusual activity included to test "
                    "false-positive behavior."
                ),
            }

        else:
            label = {
                "transaction_id": transaction_id,
                "fraud_label": 0,
                "fraud_type": "NONE",
                "scenario_id": "NORMAL_BASELINE",
                "label_reason": (
                    "Provisional synthetic non-fraud example."
                ),
            }

        labels.append(label)

    return labels


def save_labels(labels):
    """Write labels to a separate CSV file."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_file = OUTPUT_DIR / "labels.csv"

    fieldnames = [
        "transaction_id",
        "fraud_label",
        "fraud_type",
        "scenario_id",
        "label_reason",
    ]

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(labels)

    print(f"Label records generated: {len(labels)}")
    print(f"Output file: {output_file}")


def main():
    transaction_file = OUTPUT_DIR / "transactions.csv"
    account_file = OUTPUT_DIR / "accounts.csv"

    if not transaction_file.exists():
        raise FileNotFoundError("transactions.csv not found")

    if not account_file.exists():
        raise FileNotFoundError("accounts.csv not found")

    transactions = load_csv(transaction_file)
    accounts = load_csv(account_file)

    labels = generate_labels(transactions, accounts)
    save_labels(labels)

    fraud_count = sum(row["fraud_label"] == 1 for row in labels)
    normal_count = len(labels) - fraud_count

    print(f"Fraud-labelled transactions: {fraud_count}")
    print(f"Non-fraud transactions: {normal_count}")


if __name__ == "__main__":
    main()
