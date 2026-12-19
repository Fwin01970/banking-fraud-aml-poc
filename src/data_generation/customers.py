
"""Generate synthetic customer master records."""

import csv
import random
from datetime import date, timedelta

from data_generation.config import (
    AGE_BANDS,
    CUSTOMER_COUNT,
    CUSTOMER_END_DATE,
    CUSTOMER_SEGMENTS,
    CUSTOMER_START_DATE,
    GENERATION_SEED,
    OUTPUT_DIR,
    REGIONS,
    RISK_PROFILES,
)


def random_date(start_date: str, end_date: str, rng: random.Random) -> str:
    """Return a reproducible random date between two dates."""

    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    days_between = (end - start).days
    selected_day = rng.randint(0, days_between)

    return (start + timedelta(days=selected_day)).isoformat()


def generate_customers(
    count: int = CUSTOMER_COUNT,
    seed: int = GENERATION_SEED,
) -> list[dict]:
    """Generate synthetic customer records."""

    rng = random.Random(seed)
    customers = []

    for number in range(1, count + 1):
        customer = {
            "customer_id": f"CUST-{number:05d}",
            "customer_segment": rng.choice(CUSTOMER_SEGMENTS),
            "age_band": rng.choice(AGE_BANDS),
            "region": rng.choice(REGIONS),
            "risk_profile": rng.choice(RISK_PROFILES),
            "expected_account_count": rng.choices(
                [1, 2, 3],
                weights=[70, 25, 5],
                k=1,
            )[0],
            "customer_start_date": random_date(
                CUSTOMER_START_DATE,
                CUSTOMER_END_DATE,
                rng,
            ),
        }

        customers.append(customer)

    return customers


def save_customers(customers: list[dict]) -> None:
    """Save customer records to CSV."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "customers.csv"

    fieldnames = [
        "customer_id",
        "customer_segment",
        "age_band",
        "region",
        "risk_profile",
        "expected_account_count",
        "customer_start_date",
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
        writer.writerows(customers)

    print(f"Customer records generated: {len(customers)}")
    print(f"Output file: {output_file}")


def main() -> None:
    """Generate and save the customer dataset."""

    customers = generate_customers()
    save_customers(customers)


if __name__ == "__main__":
    main()
