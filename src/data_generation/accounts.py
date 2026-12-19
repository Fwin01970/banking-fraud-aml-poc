
"""Generate synthetic bank account master records."""

import csv
import random
from datetime import date, timedelta

from data_generation.config import GENERATION_SEED, OUTPUT_DIR


# Fixed end date makes account generation reproducible.
ACCOUNT_END_DATE = date(2026, 12, 17)

ACCOUNT_TYPES = ["SAVINGS", "CURRENT"]

TRANSACTION_FREQUENCIES = [
    "DAILY",
    "WEEKLY",
    "MONTHLY",
]

# Illustrative synthetic INR spending ranges.
SPENDING_RANGES = {
    "SAVINGS": (500, 50000),
    "CURRENT": (5000, 250000),
}

PROFILE_BY_SEGMENT = {
    "RETAIL": "PERSONAL_SPENDING",
    "SALARIED": "SALARY_AND_PERSONAL_SPENDING",
    "SELF_EMPLOYED": "BUSINESS_AND_PERSONAL_SPENDING",
    "SMALL_BUSINESS": "BUSINESS_TRANSACTIONS",
}


def random_account_date(
    customer_start_date: str,
    rng: random.Random,
) -> str:
    """Generate an account opening date on or after customer start date."""

    start = date.fromisoformat(customer_start_date)

    if start > ACCOUNT_END_DATE:
        raise ValueError(
            f"Customer start date {start} is after dataset end date "
            f"{ACCOUNT_END_DATE}"
        )

    available_days = (ACCOUNT_END_DATE - start).days

    selected_day = rng.randint(0, available_days)

    return (start + timedelta(days=selected_day)).isoformat()


def generate_accounts(
    customers: list[dict],
    seed: int = GENERATION_SEED,
) -> list[dict]:
    """Generate accounts linked to existing customers."""

    rng = random.Random(seed + 1)
    accounts = []
    account_number = 1

    for customer in customers:
        account_count = int(customer["expected_account_count"])

        for _ in range(account_count):
            account_type = rng.choices(
                ACCOUNT_TYPES,
                weights=[85, 15],
                k=1,
            )[0]

            spending_min, spending_max = SPENDING_RANGES[
                account_type
            ]

            normal_spending_min = rng.randint(
                spending_min,
                spending_max // 2,
            )

            normal_spending_max = rng.randint(
                normal_spending_min + 100,
                spending_max,
            )

            account = {
                "account_id": f"ACC-{account_number:06d}",
                "customer_id": customer["customer_id"],
                "account_type": account_type,
                "account_opening_date": random_account_date(
                    customer["customer_start_date"],
                    rng,
                ),
                "account_status": rng.choices(
                    ["ACTIVE", "DORMANT"],
                    weights=[90, 10],
                    k=1,
                )[0],
                "expected_transaction_profile": (
                    PROFILE_BY_SEGMENT[
                        customer["customer_segment"]
                    ]
                ),
                "normal_spending_min": normal_spending_min,
                "normal_spending_max": normal_spending_max,
                "normal_transaction_frequency": rng.choice(
                    TRANSACTION_FREQUENCIES
                ),
                "primary_location": customer["region"],
                "primary_device_id": (
                    f"DEVICE-{account_number:06d}"
                ),
            }

            accounts.append(account)
            account_number += 1

    return accounts


def save_accounts(accounts: list[dict]) -> None:
    """Save generated accounts to CSV."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "accounts.csv"

    fieldnames = [
        "account_id",
        "customer_id",
        "account_type",
        "account_opening_date",
        "account_status",
        "expected_transaction_profile",
        "normal_spending_min",
        "normal_spending_max",
        "normal_transaction_frequency",
        "primary_location",
        "primary_device_id",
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
        writer.writerows(accounts)

    print(f"Account records generated: {len(accounts)}")
    print(f"Output file: {output_file}")


def main() -> None:
    """Read customers, generate accounts and save the result."""

    customer_file = OUTPUT_DIR / "customers.csv"

    if not customer_file.exists():
        raise FileNotFoundError(
            "customers.csv not found. Generate customers first."
        )

    with customer_file.open(
        mode="r",
        newline="",
        encoding="utf-8",
    ) as csv_file:
        customers = list(csv.DictReader(csv_file))

    accounts = generate_accounts(customers)
    save_accounts(accounts)


if __name__ == "__main__":
    main()
