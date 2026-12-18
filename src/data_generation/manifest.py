
"""Build a metadata manifest for the generated synthetic dataset."""

import csv
import hashlib
import json
from datetime import datetime, timezone

from data_generation.config import (
    DATASET_VERSION,
    GENERATION_SEED,
    GENERATOR_VERSION,
    OUTPUT_DIR,
    TRANSACTION_PERIOD_END,
    TRANSACTION_PERIOD_START,
)


DATA_FILES = [
    "customers.csv",
    "accounts.csv",
    "transactions.csv",
    "labels.csv",
    "scenario_fixtures.jsonl",
    "transfer_details.csv",
]


def calculate_sha256(file_path):
    """Calculate the SHA256 checksum of a file."""
    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def inspect_csv(file_path):
    """Return the row count and column names of a CSV file."""
    with file_path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    return {
        "record_count": len(rows),
        "columns": reader.fieldnames or [],
        "rows": rows,
    }


def inspect_jsonl(file_path):
    """Read JSONL records and return their count."""
    with file_path.open("r", encoding="utf-8") as file:
        records = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    return records


def build_manifest():
    """Build dataset metadata and file checksums."""

    missing_files = [
        filename
        for filename in DATA_FILES
        if not (OUTPUT_DIR / filename).exists()
    ]

    if missing_files:
        raise FileNotFoundError(
            f"Missing generated files: {missing_files}"
        )

    files_metadata = {}
    inspected_data = {}

    for filename in DATA_FILES:
        file_path = OUTPUT_DIR / filename

        if filename.endswith(".csv"):
            details = inspect_csv(file_path)
            inspected_data[filename] = details["rows"]

            files_metadata[filename] = {
                "record_count": details["record_count"],
                "columns": details["columns"],
                "sha256": calculate_sha256(file_path),
            }

        else:
            records = inspect_jsonl(file_path)
            inspected_data[filename] = records

            files_metadata[filename] = {
                "record_count": len(records),
                "sha256": calculate_sha256(file_path),
            }

    labels = inspected_data["labels.csv"]

    fraud_distribution = {
        "fraud": sum(
            row["fraud_label"] == "1"
            for row in labels
        ),
        "non_fraud": sum(
            row["fraud_label"] == "0"
            for row in labels
        ),
    }

    scenarios = inspected_data["scenario_fixtures.jsonl"]

    scenario_distribution = {
        "positive": sum(
            scenario["expected_detection_result"] is True
            for scenario in scenarios
        ),
        "negative": sum(
            scenario["expected_detection_result"] is False
            for scenario in scenarios
        ),
    }

    manifest = {
        "dataset_name": "Banking Fraud and AML Synthetic Dataset",
        "dataset_version": DATASET_VERSION,
        "generator_version": GENERATOR_VERSION,
        "generation_seed": GENERATION_SEED,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "transaction_event_schema_version": "transaction-event.v1",
        "currency": "INR",
        "transaction_date_range": {
            "start": TRANSACTION_PERIOD_START,
            "end": TRANSACTION_PERIOD_END,
        },
        "row_counts": {
            filename: metadata["record_count"]
            for filename, metadata in files_metadata.items()
        },
        "fraud_label_distribution": fraud_distribution,
        "aml_scenario_distribution": scenario_distribution,
        "files": files_metadata,
        "limitations": [
            "All records are synthetic demonstration data.",
            "Fraud labels are provisional and pending Monesh's review.",
            "AML scenarios are provisional and pending Monika's review.",
            "AML A01 scenario fixtures are populated with synthetic transaction IDs; detection thresholds remain provisional and pending Monika's review.",
            "The initial dataset volume and fraud rate are development assumptions.",
            "This dataset is not representative of real banking activity.",
            "No regulatory thresholds or production detection claims are implied.",
        ],
    }

    return manifest


def save_manifest(manifest):
    """Write the manifest as formatted JSON."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "dataset_manifest.json"

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(manifest, file, indent=4)

    print("Dataset manifest generated successfully.")
    print(f"Output file: {output_file}")
    print(f"Dataset version: {manifest['dataset_version']}")
    print(f"Generation seed: {manifest['generation_seed']}")
    print(f"File entries: {len(manifest['files'])}")


def main():
    manifest = build_manifest()
    save_manifest(manifest)


if __name__ == "__main__":
    main()
