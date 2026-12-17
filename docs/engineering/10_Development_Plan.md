# Individual Development Plan

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

Documentation accountability: Monesh Satav prepares and consolidates all 14 documents; Shrinath and Monika review their technical sections. Development ownership remains distributed.

| Week | Shrinath Chate | Monesh Satav | Monika Murugesan |
|---|---|---|---|
| 1 | Schema, fixtures, simulator and tests | EDA, labels, baseline model | AML scenarios, alert schema, pattern unit tests |
| 2 | Validation, deduplication, features, stream adapter | Compare models, scoring, rule engine | Pattern detector, alert persistence |
| 3 | DB integration and stream recovery | Live scoring and explanations | Case API, audit, state transition tests |
| 4 | Live feed UI, integration and load tests | Risk/metrics UI, model evaluation | Alert/case UI, end-to-end investigation |
| 5 buffer | Setup reliability | Model evidence and rehearsal | Workflow evidence and rehearsal |

## Deliverables and dependencies
Shrinath: sample transaction and feature contracts first; simulator, validation, feature functions, DB scripts and tests. Monesh: training script, model manifest, score and rule APIs, evaluation report, tests; depends on feature contract and labeled data. Monika: AML patterns, evidence linkage, alert/case schema, investigation endpoints and tests; depends on event contract. All implement their Python logic independently using fixtures before integration. Each owns one UI view but Python work is mandatory.

## Working agreement
One repository; feature branches and pull requests. Shrinath reviews Monesh, Monesh reviews Monika, Monika reviews Shrinath. Each PR includes tests and a short explanation. Shared schema changes require all three approvals. Weekly integration checkpoint; keep issues with owner, acceptance condition and dependency. Done means code runs locally, tests pass, docs updated and owner can explain implementation. Monesh maintains documentation versions and approval log.
