# High-Level Design (HLD)

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

## Logical architecture
```
Simulator -> Event adapter -> Validation / deduplication -> Feature engine
                                      |                         |
                                      |                  ML scorer + fraud rules
                                      |                         |
                                      +----> AML detector <-----+ (independent history)
                                                  |
Transactions / scores / alerts / cases / audit -> PostgreSQL
                                                  |
                                              FastAPI
                                                  |
                                            React dashboard
```
AML consumes validated payments and historical state, not ML predictions. Both detectors use the shared alert contract.

## Components
Simulator publishes a versioned event; ingestion validates and stores it. Features use only earlier transactions. ML scorer loads a fixed local model artifact and persists score, model version and explanation. AML detects patterns from committed history. Alert service persists independent alerts and opens cases on investigator action. API exposes read views and controlled case updates. React polls every 1 second for demo data.

## Event and recovery model
Preferred Kafka adapter if approved: one transaction topic, keyed by source account; one sequential processing consumer for PoC consistency. Commit offset only after database transaction succeeds. Queue fallback: bounded asyncio.Queue in one backend process with backpressure; not durable and not equivalent to Kafka. In either mode, unique transaction IDs and alert fingerprints enforce idempotency; rejected records stored separately. If processing fails, roll back and retry; no silent success. Limit demo to ordered events, flag late arrivals for review. Do not run multiple queue-mode workers.

## Architecture decisions
ADR-01: no Docker (confirmed restriction). ADR-02: FastAPI instead of Spring Boot (pending). ADR-03: Kafka preferred; queue fallback pending access approval. ADR-04: PostgreSQL and React retained, availability unverified. ADR-05: no live bank data, local-only service exposure. ADR-06: supervised ML primary; rules independent supplementary alerts.

Trust boundary: browser calls API only; database credentials and model artifact stay backend-side. Use environment configuration, parameterized queries and limited DB privileges. Demo only; no enterprise authentication or high availability claim.
