# Setup & Deployment Guide (Docker-free)

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

## Prerequisites and access checks
Windows development assumption. Verify approved Python 3.12, Git, Node.js supported by chosen React tooling, PostgreSQL, and VS Code. Kafka and compatible JDK only if approved; confirm exact versions against approved distribution documentation. No Docker installation. If software cannot be installed, escalate or request an approved shared dev environment; do not bypass organizational restrictions.

## Proposed repository commands (run after files are implemented)
```bat
cd banking-fraud-aml-poc
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
copy .env.example .env
```
Set DATABASE_URL to approved local PostgreSQL credentials, STREAM_MODE=queue or kafka, MODEL_PATH=models/fraud.joblib, FEATURE_VERSION=v1. Keep .env ignored. Create separate app and test databases using approved DB tools; apply versioned migrations and seed accounts. Proposed commands to implement: python -m scripts.setup_database; python -m ingestion.generate_dataset; python -m fraud_detection.train; python -m pytest -q.

Start backend: `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000` (single worker in queue mode). Start frontend in separate terminal: `cd frontend`, `npm ci`, `npm run dev -- --host 127.0.0.1`. Start simulator with `python -m ingestion.simulator` in root activated venv; in queue mode simulator posts via HTTP. If Kafka mode approved, start broker using version-specific instructions and configure bootstrap servers/topic before backend. Check /health, UI and normal fixture. Stop simulator first, drain queue, then stop frontend/backend; stop Kafka only if locally owned. Do not commit credentials.

## Scripts to implement
setup.bat (venv/dependencies), start_all.bat (service startup/readiness), stop_all.bat (only processes started by scripts), run_tests.bat, setup_database.py (idempotent migration/seed). Pin dependencies and commit lockfiles after environment validation. Troubleshooting: check Python interpreter, port conflicts, DB connection, model artifact/hash, CORS loopback origin and queue saturation. These commands describe proposed interfaces, not existing executable scripts.
