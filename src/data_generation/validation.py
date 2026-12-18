
"""Central validation for the synthetic banking fraud and AML dataset."""

import csv
import json
from datetime import datetime
from pathlib import Path

from pydantic import ValidationError

from data_generation.config import OUTPUT_DIR
from shared.contracts import TransactionEvent


def load_csv(filename):
    """Load a CSV file as a list of dictionaries."""
    file_path = OUTPUT_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Required file not found: {file_path}")

    with file_path.open("r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def load_jsonl(filename):
    """Load a JSON Lines file as a list of dictionaries."""
    file_path = OUTPUT_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"Required file not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def check_unique_ids(rows, field_name, dataset_name, errors):
    """Check whether an ID field contains duplicate values."""
    values = [row[field_name] for row in rows]
    duplicates = sorted({
        value for value in values
        if values.count(value) > 1
    })

    if duplicates:
        errors.append(
            f"{dataset_name}: duplicate {field_name} values: "
            f"{duplicates[:5]}"
        )
    else:
        print(f"PASS: {dataset_name} has unique {field_name} values")


def validate_dataset():
    """Run cross-file integrity and transaction contract checks."""
    errors = []
    warnings = []

    customers = load_csv("customers.csv")
    accounts = load_csv("accounts.csv")
    transactions = load_csv("transactions.csv")
    labels = load_csv("labels.csv")
    scenarios = load_jsonl("scenario_fixtures.jsonl")
    transfer_details = load_csv("transfer_details.csv")

    print("Starting synthetic dataset validation...")
    print()

    # 1. Check unique identifiers.
    check_unique_ids(
        customers, "customer_id", "Customers", errors
    )
    check_unique_ids(
        accounts, "account_id", "Accounts", errors
    )
    check_unique_ids(
        transactions, "transaction_id", "Transactions", errors
    )
    check_unique_ids(
        labels, "transaction_id", "Labels", errors
    )
    check_unique_ids(
        scenarios, "scenario_id", "AML scenarios", errors
    )

    # 2. Check customer references in accounts.
    customer_ids = {row["customer_id"] for row in customers}
    account_ids = {row["account_id"] for row in accounts}

    invalid_account_customers = [
        row["account_id"]
        for row in accounts
        if row["customer_id"] not in customer_ids
    ]

    if invalid_account_customers:
        errors.append(
            f"Accounts reference unknown customers: "
            f"{invalid_account_customers[:5]}"
        )
    else:
        print("PASS: All accounts reference existing customers")

    # 3. Check transaction references and customer/account ownership.
    transaction_ids = {
        row["transaction_id"] for row in transactions
    }
    invalid_transaction_references = []
    mismatched_owners = []

    account_lookup = {
        row["account_id"]: row for row in accounts
    }

    for transaction in transactions:
        account = account_lookup.get(transaction["account_id"])

        if transaction["customer_id"] not in customer_ids:
            invalid_transaction_references.append(
                transaction["transaction_id"]
            )
        elif account is None:
            invalid_transaction_references.append(
                transaction["transaction_id"]
            )
        elif account["customer_id"] != transaction["customer_id"]:
            mismatched_owners.append(
                transaction["transaction_id"]
            )

    if invalid_transaction_references:
        errors.append(
            "Transactions contain unknown customer/account references: "
            f"{invalid_transaction_references[:5]}"
        )
    else:
        print("PASS: All transactions reference existing customers/accounts")

    if mismatched_owners:
        errors.append(
            "Transaction customer/account ownership mismatches: "
            f"{mismatched_owners[:5]}"
        )
    else:
        print("PASS: Transaction customer/account ownership is consistent")

    # 4. Validate each transaction against the existing event contract.
    contract_errors = []

    contract_fields = set(TransactionEvent.model_fields)

    for row in transactions:
        payload = {
            key: value
            for key, value in row.items()
            if key in contract_fields
        }

        try:
            event = TransactionEvent.model_validate(payload)

            original_time = datetime.fromisoformat(
                row["occurred_at"].replace("Z", "+00:00")
            )

            if original_time.utcoffset() is None:
                contract_errors.append(
                    f"{row['transaction_id']}: timestamp has no timezone"
                )
            elif original_time.utcoffset().total_seconds() != 0:
                contract_errors.append(
                    f"{row['transaction_id']}: timestamp is not UTC"
                )

            if event.currency != "INR":
                contract_errors.append(
                    f"{row['transaction_id']}: currency is not INR"
                )

        except (ValidationError, ValueError) as error:
            contract_errors.append(
                f"{row['transaction_id']}: {error}"
            )

    if contract_errors:
        errors.append(
            f"Transaction contract failures ({len(contract_errors)}): "
            f"{contract_errors[:5]}"
        )
    else:
        print(
            f"PASS: All {len(transactions)} transactions satisfy "
            "the event contract and UTC requirement"
        )

    # 5. Check fraud label coverage and values.
    label_ids = [row["transaction_id"] for row in labels]
    label_id_set = set(label_ids)

    missing_labels = transaction_ids - label_id_set
    unknown_label_ids = label_id_set - transaction_ids

    invalid_label_values = [
        row["transaction_id"]
        for row in labels
        if row["fraud_label"] not in {"0", "1"}
    ]

    if missing_labels:
        errors.append(
            f"Transactions missing labels: {len(missing_labels)}"
        )
    else:
        print("PASS: Every transaction has a fraud label")

    if unknown_label_ids:
        errors.append(
            f"Labels reference unknown transactions: "
            f"{sorted(unknown_label_ids)[:5]}"
        )
    else:
        print("PASS: All labels reference existing transactions")

    if invalid_label_values:
        errors.append(
            f"Invalid fraud_label values: {invalid_label_values[:5]}"
        )
    else:
        print("PASS: Fraud labels contain only 0 or 1")

    # 6. Check AML scenario references.
    scenario_transaction_errors = []
    empty_scenarios = []

    for scenario in scenarios:
        scenario_ids = scenario.get("transaction_ids", [])
        supporting_ids = scenario.get(
            "expected_supporting_transaction_ids", []
        )

        if not scenario_ids:
            empty_scenarios.append(scenario["scenario_id"])

        for transaction_id in scenario_ids + supporting_ids:
            if transaction_id not in transaction_ids:
                scenario_transaction_errors.append(
                    f"{scenario['scenario_id']}: {transaction_id}"
                )

    if scenario_transaction_errors:
        errors.append(
            "AML scenarios reference unknown transactions: "
            f"{scenario_transaction_errors[:5]}"
        )
    else:
        print("PASS: All populated AML transaction references are valid")

    if empty_scenarios:
        warnings.append(
            "AML scenarios have empty transaction ID arrays: "
            f"{empty_scenarios}"
        )

    # 7. Validate transfer details.
    transfer_errors = []

    check_unique_ids(
        transfer_details,
        "transaction_id",
        "Transfer details",
        transfer_errors,
    )

    transaction_lookup = {
        row["transaction_id"]: row for row in transactions
    }

    for transfer in transfer_details:
        transaction_id = transfer["transaction_id"]
        sender_id = transfer["sender_account_id"]
        receiver_id = transfer["receiver_account_id"]

        transaction = transaction_lookup.get(transaction_id)
        sender = account_lookup.get(sender_id)
        receiver = account_lookup.get(receiver_id)

        if transaction is None:
            transfer_errors.append(
                f"{transaction_id}: unknown transaction"
            )
            continue

        if sender is None:
            transfer_errors.append(
                f"{transaction_id}: unknown sender account {sender_id}"
            )

        if receiver is None:
            transfer_errors.append(
                f"{transaction_id}: unknown receiver account {receiver_id}"
            )

        if sender is not None and sender["account_status"] != "ACTIVE":
            transfer_errors.append(
                f"{transaction_id}: sender account is not ACTIVE"
            )

        if receiver is not None and receiver["account_status"] != "ACTIVE":
            transfer_errors.append(
                f"{transaction_id}: receiver account is not ACTIVE"
            )

        if sender_id == receiver_id:
            transfer_errors.append(
                f"{transaction_id}: sender and receiver are identical"
            )

        if transaction["merchant_category"] != "TRANSFER":
            transfer_errors.append(
                f"{transaction_id}: transaction is not a TRANSFER"
            )

        transfer_timestamp = datetime.fromisoformat(
            transfer["occurred_at"].replace("Z", "+00:00")
        )
        transaction_timestamp = datetime.fromisoformat(
            transaction["occurred_at"].replace("Z", "+00:00")
        )

        if transfer_timestamp != transaction_timestamp:
            transfer_errors.append(
                f"{transaction_id}: timestamp mismatch"
            )

    if transfer_errors:
        errors.append(
            f"Transfer details validation failures "
            f"({len(transfer_errors)}): {transfer_errors[:10]}"
        )
    else:
        print(
            f"PASS: All {len(transfer_details)} transfer records "
            "have valid account references and timestamps"
        )

    # 7. Display summary.
    print()
    print("DATASET SUMMARY")
    print(f"Customers: {len(customers)}")
    print(f"Accounts: {len(accounts)}")
    print(f"Transactions: {len(transactions)}")
    print(f"Transfer details: {len(transfer_details)}")
    print(f"Labels: {len(labels)}")
    print(f"AML scenarios: {len(scenarios)}")

    fraud_count = sum(
        row["fraud_label"] == "1"
        for row in labels
    )
    print(f"Fraud-labelled transactions: {fraud_count}")
    print(f"Non-fraud-labelled transactions: {len(labels) - fraud_count}")

    print()
    print("VALIDATION WARNINGS")

    if warnings:
        for warning in warnings:
            print(f"WARNING: {warning}")
    else:
        print("None")

    print()
    print("VALIDATION ERRORS")

    if errors:
        for error in errors:
            print(f"FAIL: {error}")
    else:
        print("None")

    print()
    if errors:
        print("OVERALL: FAIL")
        return False

    print("OVERALL: PASS")
    return True


def main():
    try:
        passed = validate_dataset()
    except (FileNotFoundError, KeyError, json.JSONDecodeError) as error:
        print(f"VALIDATION COULD NOT COMPLETE: {error}")
        raise SystemExit(1)

    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
