# Banking Fraud & AML PoC

AI-driven banking transaction fraud detection and Anti-Money Laundering (AML) monitoring using synthetic banking data.

## Current Status

**Phase:** Synthetic Data Generation and Validation

Completed:
- Synthetic customer and account data generation.
- Baseline transaction generation.
- Fraud label generation.
- Transfer relationship generation.
- AML A01 positive and negative scenario fixtures.
- Dataset manifest generation with file metadata and checksums.
- Dataset validation.
- Automated test suite: 13 tests passed.

Next:
- Review and approve the synthetic dataset with the team.
- Implement and validate the AML detection logic.
- Continue fraud ML feature engineering and model development.
- Integrate ingestion, fraud scoring, and AML monitoring components.

## Project Principles

- Synthetic banking data only.
- Machine-learning-based fraud scoring supplemented by independent AML rules.
- AML detection remains independent of ML fraud predictions.
- Human investigators retain decision authority.
- No automatic payment blocking.
- Docker is excluded; local Windows-compatible execution is the baseline.

## Technology Direction

- Backend: Python and FastAPI.
- Frontend: React.
- Database: PostgreSQL.
- Event processing: Kafka, with an asyncio-based fallback for local development.
- Analytics and ML: Azure Databricks Serverless and Databricks SQL Warehouse.

## Repository Structure

- `docs/` — Project decisions, requirements and lifecycle records.
- `src/` — Application and data-generation packages.
- `tests/` — Automated tests.
- `scripts/` — Setup and execution helpers.
- `data/` — Synthetic datasets, fixtures, manifests and dataset documentation.
- `models/` — Approved local model artifacts and manifests.

## Synthetic Dataset

The current generated dataset includes:
- 100 customers.
- 130 accounts.
- 5,009 transactions.
- 5,009 fraud labels.
- 508 transfer relationships.
- 4 AML A01 scenario fixtures.

See [`data/README.md`](data/README.md) for dataset details, generation configuration, regeneration instructions and validation information.

## Important Disclaimer

This is a Proof of Concept using synthetic data. Fraud labels and AML thresholds are provisional and must not be interpreted as approved banking policies, production controls or regulatory compliance validation.
