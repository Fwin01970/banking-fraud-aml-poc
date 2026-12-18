# Project Kickoff and Execution Plan

**Project:** Banking Fraud and AML PoC  
**Status:** Implementation kickoff  
**Date:** 17 December 2026

## 1. Approved technical direction

The following decisions are approved and should be treated as baseline implementation decisions:

- Backend: Python FastAPI
- Database: PostgreSQL
- Frontend: React
- Event processing: Kafka where available; bounded `asyncio.Queue` fallback where Kafka is unavailable
- Data: Synthetic data only
- Model: Supervised fraud model with independent AML rule-based alerts
- Deployment scope: Local, bounded PoC environment
- Human review: Required for investigation decisions
- Automatic payment blocking: Out of scope
- Docker: Not required

The team should proceed with implementation and should not wait for another approval cycle for these decisions.

## 2. Current starting phase

The project is entering **Phase 1: Foundation and Vertical Slice**.

The objective of Phase 1 is to create one working path from a synthetic transaction event to validation, persistence, scoring/alert generation, and API response. The first phase does not require the complete dashboard or production-scale behavior.

## 3. Phase 1 deliverables

1. Finalize and version the shared event, score, alert, case, and audit contracts.
2. Create a small deterministic synthetic dataset and scenario fixtures.
3. Implement the ingestion adapter with Kafka mode and queue fallback behind a common interface.
4. Implement PostgreSQL schema, migrations, and repository interfaces.
5. Create the FastAPI application with health and transaction ingestion endpoints.
6. Add a first fraud scoring flow using a clearly versioned baseline model or approved baseline scoring component.
7. Add at least one approved AML detection scenario.
8. Persist transactions, scores, alerts, and cases with idempotency controls.
9. Add tests for validation, duplicate events, persistence, scoring, AML detection, and API responses.
10. Demonstrate one complete transaction-to-alert workflow locally.

## 4. Recommended ownership

| Workstream | Primary responsibility | First output |
|---|---|---|
| Shared contracts and integration | Backend/Integration owner | Versioned Pydantic contracts and fixtures |
| Synthetic data and simulator | Data owner | Dataset files, manifest, and simulator input |
| Fraud ML | ML owner | Feature pipeline, baseline model, metrics, and manifest |
| AML detection | AML owner | Approved scenarios, detector, and alert fixtures |
| PostgreSQL | Database owner | Schema, migrations, repositories, and seed script |
| FastAPI | Backend owner | Application skeleton, health route, and ingestion API |
| React dashboard | Frontend owner | Initial dashboard shell and API client |
| QA and demo evidence | QA/demo owner | Test plan, execution evidence, and vertical-slice demo |

## 5. Execution rules

- Work can proceed in parallel, but all shared contracts must be versioned before integration.
- Every task must include tests and a documentation update where applicable.
- Use synthetic data only; do not commit credentials, PII, or live banking data.
- Fraud labels, AML scenario IDs, and investigator decisions must not be model features.
- Do not silently replace missing model scores with zero.
- Queue mode must be clearly identified as a fallback and must not be represented as equivalent to Kafka.
- Do not implement automatic payment blocking.
- Record actual test commands, results, commit hash, and known limitations.

## 6. Definition of done for the first vertical slice

The first slice is complete when:

- A synthetic transaction can be submitted through the approved ingestion path.
- The event is validated and persisted in PostgreSQL.
- Duplicate submission is handled idempotently.
- A fraud score or approved baseline result is generated and persisted.
- At least one AML rule can generate an alert with supporting transaction IDs.
- The alert is visible through an API endpoint.
- Automated tests pass from event validation through alert creation.
- The complete flow can be demonstrated locally using documented commands.

## 7. Immediate team action

Each owner must reply with the following information before implementation begins:

```text
Owner:
Workstream:
Phase 1 task:
First deliverable:
Expected completion date:
Dependencies:
Current blocker:
Test evidence planned:
```

The project lead will use these responses to create the execution tracker and resolve cross-team dependencies.
