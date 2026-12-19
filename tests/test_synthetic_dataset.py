
"""Automated tests for the generated synthetic banking dataset."""

import csv
import json

from data_generation.config import OUTPUT_DIR
from data_generation.validation import validate_dataset


def test_generated_dataset_validation_passes():
    """The complete generated dataset should pass central validation."""
    assert validate_dataset() is True


def test_aml_scenario_fixtures_have_required_fields():
    """AML scenario fixtures should contain all required fields."""

    file_path = OUTPUT_DIR / "scenario_fixtures.jsonl"

    with file_path.open(encoding="utf-8") as file:
        scenarios = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    required_fields = {
        "scenario_id",
        "scenario_name",
        "description",
        "transaction_ids",
        "expected_alert_type",
        "expected_risk_category",
        "expected_supporting_transaction_ids",
        "expected_detection_result",
        "notes",
    }

    assert len(scenarios) == 4

    for scenario in scenarios:
        assert required_fields.issubset(scenario.keys())
        assert isinstance(scenario["transaction_ids"], list)
        assert scenario["transaction_ids"]
        assert isinstance(
            scenario["expected_supporting_transaction_ids"], list
        )
        assert isinstance(scenario["expected_detection_result"], bool)


def test_a01_scenarios_have_expected_results():
    """A01 fixtures should contain two positive and two negative cases."""

    file_path = OUTPUT_DIR / "scenario_fixtures.jsonl"

    with file_path.open(encoding="utf-8") as file:
        scenarios = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    scenario_results = {
        scenario["scenario_id"]: scenario["expected_detection_result"]
        for scenario in scenarios
    }

    assert scenario_results == {
        "A01-P01": True,
        "A01-P02": True,
        "A01-N01": False,
        "A01-N02": False,
    }


def test_transfer_details_have_valid_structure():
    """Transfer details should contain all required fields."""

    file_path = OUTPUT_DIR / "transfer_details.csv"

    with file_path.open(newline="", encoding="utf-8") as file:
        transfers = list(csv.DictReader(file))

    required_fields = {
        "transaction_id",
        "sender_account_id",
        "receiver_account_id",
        "occurred_at",
    }

    assert len(transfers) == 508

    for transfer in transfers:
        assert required_fields.issubset(transfer.keys())
        assert transfer["transaction_id"]
        assert transfer["sender_account_id"]
        assert transfer["receiver_account_id"]
        assert transfer["occurred_at"]


def test_transfer_details_have_unique_transaction_ids():
    """Each transfer transaction should appear only once."""

    file_path = OUTPUT_DIR / "transfer_details.csv"

    with file_path.open(newline="", encoding="utf-8") as file:
        transfers = list(csv.DictReader(file))

    transaction_ids = [
        row["transaction_id"] for row in transfers
    ]

    assert len(transaction_ids) == len(set(transaction_ids))
