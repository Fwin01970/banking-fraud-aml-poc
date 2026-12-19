
"""Configuration for synthetic banking dataset generation."""

from pathlib import Path

# Project location
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Dataset output location
OUTPUT_DIR = PROJECT_ROOT / "data" / "generated"

# Dataset configuration
DATASET_VERSION = "1.0.0"
GENERATOR_VERSION = "1.0.0"
GENERATION_SEED = 20261217

# Initial POC volume
CUSTOMER_COUNT = 100

# Synthetic customer profile categories
CUSTOMER_SEGMENTS = [
    "RETAIL",
    "SALARIED",
    "SELF_EMPLOYED",
    "SMALL_BUSINESS",
]

AGE_BANDS = [
    "18-25",
    "26-35",
    "36-45",
    "46-60",
    "60+",
]

REGIONS = [
    "WEST",
    "NORTH",
    "SOUTH",
    "EAST",
    "CENTRAL",
]

RISK_PROFILES = [
    "LOW",
    "MEDIUM",
    "HIGH",
]

# Customer start-date range
CUSTOMER_START_DATE = "2018-01-01"
CUSTOMER_END_DATE = "2025-12-31"


# Synthetic transaction configuration
TRANSACTION_COUNT = 5000

TRANSACTION_PERIOD_START = "2026-01-01"
TRANSACTION_PERIOD_END = "2026-12-17"


# Provisional fraud-label configuration
FRAUD_LABEL_RATE = 0.02
LEGITIMATE_UNUSUAL_COUNT = 50