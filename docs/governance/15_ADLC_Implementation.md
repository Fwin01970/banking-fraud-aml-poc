# ADLC Implementation for the Banking Fraud & AML PoC

**Version:** 0.1  
**Status:** Proposed working process  
**Date:** 17 December 2026  
**Interpretation:** Agent/AI Development Lifecycle (ADLC)

## 1. Purpose

ADLC is applied here as an iterative lifecycle for the AI-enabled fraud and AML system. It complements the existing engineering workflow; it does not replace requirements traceability, code review, testing, security review or human approval.

The PoC is not an autonomous decision-maker. It produces fraud scores and alerts for investigator review. No payment blocking or automatic customer action is permitted.

## 2. Lifecycle

| Stage | Application to this PoC | Required evidence | Gate |
|---|---|---|---|
| 1. Intent and evaluation design | Confirm business outcomes, users, risk boundaries, synthetic-data scope and measurable ML/AML objectives. | BRD, PRD, use cases, evaluation plan, risk register | Sponsor and team approve scope and open decisions |
| 2. Compose and build | Implement validated event contracts, feature pipeline, ML scoring, independent AML rules, APIs, persistence and investigator workflow. | HLD/LLD, schemas, source code, model manifest, decision log | Peer review and contract compatibility |
| 3. Behavioral evaluation | Test model quality, threshold boundaries, AML scenarios, false positives/negatives, failure handling, security and investigator workflow. | Test results, evaluation report, fixtures, traceability evidence | All required tests pass or deviations are documented |
| 4. Controlled deployment | Run locally in a bounded PoC environment with queue/Kafka mode explicitly identified, localhost binding and human review. | Setup guide, release checklist, demo evidence, rollback notes | Readiness checklist and management-demo approval |
| 5. Observe and improve | Monitor latency, alert volumes, model/data drift indicators, rule outcomes, audit events and user feedback; feed changes back through stages 1–3. | Run log, metrics snapshot, issue backlog, change record | Change review before model/rule/contract updates |

## 3. Non-negotiable controls

- Synthetic banking data only; no production data or real customer identities.
- Fraud ML scores, fraud rules and AML alerts remain separate signals.
- Fraud labels, scenario identifiers, investigator decisions and future transactions are excluded from model inputs.
- Human investigators retain decision authority; the system does not block payments automatically.
- Model, feature schema, threshold policy and dataset versions are recorded together.
- Every alert and investigation decision has an auditable identifier and timestamp.
- Credentials remain in environment configuration and never in source code or logs.
- A model or queue fallback is not described as production-equivalent infrastructure.

## 4. Ownership and approvals

| ADLC responsibility | Owner | Reviewers / approval |
|---|---|---|
| Intent, scope and evaluation objectives | Monesh Satav | Shrinath Chate, Monika Murugesan, sponsor |
| Event, feature and ingestion composition | Shrinath Chate | Monika Murugesan; shared-contract approval |
| ML model, scoring and model evaluation | Monesh Satav | Shrinath Chate; sponsor for thresholds |
| AML scenarios, alerts and investigation workflow | Monika Murugesan | Monesh Satav; sponsor for scenarios |
| Security, release and operational evidence | Shared | All three team members |
| Documentation consolidation | Monesh Satav | Technical owners review their sections |

Existing review rotation remains in force: Shrinath reviews Monesh, Monesh reviews Monika, and Monika reviews Shrinath.

## 5. Current baseline assessment

| Stage | Status | Evidence / gap |
|---|---|---|
| Intent and evaluation design | Implemented but unapproved | Draft BRD/PRD/use cases exist; FastAPI, Kafka/queue, AML scenarios, thresholds and final scope remain pending. |
| Compose and build | Not started | Repository contains planning documents and a minimal starter repository; no verified application implementation is present. |
| Behavioral evaluation | Not started | Test plan exists, but no project test evidence is claimed. |
| Controlled deployment | Blocked | Readiness depends on pending environment and technology decisions. |
| Observe and improve | Planned | Metrics, audit and feedback artifacts must be created after the first runnable increment. |

## 6. First ADLC increment

The next increment should be a bounded vertical slice:

1. Approve or record the pending decisions for FastAPI, queue mode, shared contracts and initial AML scenarios.
2. Implement a small validated `TransactionEvent` fixture and schema test.
3. Add one deterministic feature-calculation path used by both training fixtures and online scoring.
4. Add a baseline fraud-score interface that fails safely when the model artifact is unavailable.
5. Add one independent AML pattern detector and alert fixture.
6. Run the corresponding unit and schema tests, then update the traceability and status records.

This slice is intentionally too small to claim that the complete PoC or its ML performance is complete.

## 7. ADLC change record requirements

Every model, feature, threshold, rule, prompt-like instruction, event contract or operational behavior change must record:

- change owner and date;
- reason and affected requirement IDs;
- data/model/rule/schema versions before and after;
- evaluation cases and actual results;
- security and privacy impact;
- reviewer and approval status;
- rollback or revert approach.

