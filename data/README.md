# Synthetic Banking Dataset

## 1. Purpose

This directory contains synthetic banking data for the Banking Transaction Fraud Detection & Anti-Money Laundering (AML) Proof of Concept.

All records are artificially generated for development, testing, validation, and demonstration purposes. No real customer or banking information is used.

## 2. Dataset Overview

| Dataset | Record Count |
|---|---:|
| Customers | 100 |
| Accounts | 130 |
| Transactions | 5,009 |
| Fraud Labels | 5,009 |
| Transfer Details | 508 |
| AML Scenario Fixtures | 4 |

The transaction dataset contains 5,000 baseline transactions and 9 additional AML A01 scenario fixture transactions.

Fraud label distribution:
- Fraud-labelled transactions: 100
- Non-fraud-labelled transactions: 4,909

AML scenario fixtures:
- Positive scenarios: 2
- Negative scenarios: 2

## 3. Directory Structure

```text
data/
├── fixtures/
│   ├── duplicate_transaction.json
│   └── invalid_transaction.json
│
└── generated/
    ├── accounts.csv
    ├── customers.csv
    ├── dataset_manifest.json
    ├── labels.csv
    ├── scenario_fixtures.jsonl
    ├── transactions.csv
    └── transfer_details.csv
```

## 4. Generation Configuration

| Configuration | Value |
|---|---|
| Dataset Version | 1.0.0 |
| Generator Version | 1.0.0 |
| Main Generation Seed | 20261217 |
| Transfer Details Seed | 20261222 |
| Customer Count | 100 |
| Baseline Transaction Count | 5,000 |
| Transaction Period | 2026-01-01 to 2026-12-17 |
| Currency | INR |

The transfer relationship generator uses a separate random seed to generate reproducible receiver-account assignments.

## 5. Dataset Files

| File | Description |
|---|---|
| customers.csv | Synthetic customer profiles |
| accounts.csv | Synthetic customer account information |
| transactions.csv | Baseline and AML fixture transactions |
| labels.csv | Fraud labels for transactions |
| transfer_details.csv | Sender and receiver account relationships |
| scenario_fixtures.jsonl | AML scenario definitions and supporting transaction references |
| dataset_manifest.json | Dataset metadata, record counts, distributions and file checksums |

## 6. AML A01 Scenario Fixtures

Four synthetic fixtures are included:

| Scenario | Expected Result |
|---|---|
| A01-P01 | Positive |
| A01-P02 | Positive |
| A01-N01 | Negative |
| A01-N02 | Negative |

Proposed scenario parameters:
- Monitoring window: 10 minutes
- Cumulative outgoing threshold: 70% or more of incoming funds
- Proposed positive severity: HIGH

These parameters are provisional and pending team review. The fixtures validate the scenario data and expected outcomes; they do not establish that an AML detection engine has been implemented or validated.

AML suspiciousness is separate from fraud labelling. The nine AML fixture transactions are labelled as non-fraud.

## 7. Regenerating the Dataset

From the repository root, activate the project virtual environment and configure Python's import path:

```powershell
$env:PYTHONPATH = "$PWD\src"
```

Run:

```powershell
python -m data_generation.generate_dataset
```

The generation pipeline creates the synthetic records, appends AML fixtures, generates the manifest, and validates the resulting dataset.

## 8. Validation and Tests

Run the automated test suite from the repository root:

```powershell
python -m pytest -v
```

The current verified result is 13 passed tests.

## 9. Important Notes

- Synthetic data only; not suitable for production banking operations.
- Fraud labels are provisional POC labels, not confirmed fraud outcomes.
- AML scenario thresholds are proposed and pending review.
- AML detection must remain independent of ML fraud predictions.
- Human investigators retain decision authority.
- Scenario identifiers, labels, investigator decisions, and future outcomes must not be used as model input features.
- The dataset manifest contains file checksums and metadata for integrity verification.
