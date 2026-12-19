
"""Run the complete synthetic banking dataset generation pipeline."""

from data_generation.customers import main as generate_customers
from data_generation.accounts import main as generate_accounts
from data_generation.transactions import main as generate_transactions
from data_generation.labels import main as generate_labels
from data_generation.transfer_details import main as generate_transfer_details
from data_generation.a01_fixture_data import main as generate_a01_fixtures
from data_generation.aml_scenarios import main as generate_aml_scenarios
from data_generation.manifest import main as generate_manifest
from data_generation.validation import validate_dataset


def main():
    """Generate all dataset files and validate the final output."""

    print("=" * 65)
    print("BANKING FRAUD AND AML - DATASET GENERATION")
    print("=" * 65)

    steps = [
        ("Generate customers", generate_customers),
        ("Generate accounts", generate_accounts),
        ("Generate baseline transactions", generate_transactions),
        ("Generate baseline fraud labels", generate_labels),
        ("Generate baseline transfer details", generate_transfer_details),
        ("Append A01 fixture transactions and labels", generate_a01_fixtures),
        ("Generate AML scenarios", generate_aml_scenarios),
        ("Generate dataset manifest", generate_manifest),
    ]

    for step_name, step_function in steps:
        print()
        print(f"STEP: {step_name}")
        print("-" * 65)
        step_function()

    print()
    print("STEP: Validate complete dataset")
    print("-" * 65)

    validation_passed = validate_dataset()

    print()
    print("=" * 65)

    if validation_passed:
        print("DATASET GENERATION COMPLETED SUCCESSFULLY")
        print("Final validation: PASS")
    else:
        print("DATASET GENERATION FAILED")
        print("Final validation: FAIL")
        raise SystemExit(1)

    print("=" * 65)


if __name__ == "__main__":
    main()
