# Banking Fraud & AML PoC

AI-driven banking transaction fraud detection and AML monitoring using synthetic data.

## Current status

The repository is in the project-initialization phase. Planning documents and the ADLC working process are being consolidated before implementation.

## Principles

- Synthetic banking data only.
- Machine-learning fraud scoring supplemented by independent rules.
- AML detection remains independent of ML fraud predictions.
- Human investigators retain decision authority.
- Docker is excluded; local Windows-compatible execution is the baseline.

## Repository structure

- `docs/` — project decisions, requirements and lifecycle records
- `src/` — application packages
- `tests/` — automated tests
- `scripts/` — setup and execution helpers
- `data/` — synthetic data and manifests only
- `models/` — approved local model artifacts and manifests

See `PROJECT_STATUS.md` and `DEVELOPMENT_BACKLOG.md` for the active plan.
