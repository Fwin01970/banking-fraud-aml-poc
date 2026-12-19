# Product Requirement Document (PRD)

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

## User workflow
An operator starts a simulated stream. The dashboard shows processed transactions, ML scores and alerts. An investigator opens an alert, reviews evidence, records a decision and sees an audit history. No payment is automatically blocked.

| ID | Requirement | Acceptance condition | Implementation owner |
|---|---|---|---|
| FR-01 | Real-time monitoring | New valid events appear without manual refresh; duplicate IDs do not double-count | Shrinath |
| FR-02 | ML fraud probability scoring | Every eligible transaction has a model-versioned score in [0,1] | Monesh |
| FR-03 | Unusual transaction detection | Amount, frequency, location, device and behavior features are evaluated | Shrinath / Monesh |
| FR-04 | Rule-based alerts | Configured rule hit creates reason-coded alert even if ML score is low | Monesh |
| FR-05 | Suspicious dashboard | Filter alerts by type, risk, status and time; view live feed | All |
| FR-06 | Investigation | Open case, view evidence, record decision and audit event | Monika |
| FR-07 | Risk classification | Consistent Low/Medium/High/Critical labels from score bands | Monesh |
| FR-08 | AML monitoring (proposed) | Detect approved historical patterns and link supporting IDs | Monika |

## Non-functional requirements (proposed)
NFR-01: single local demonstration machine; 5 events/sec for 10 minutes; p95 event-to-persisted-score latency ≤2 seconds, excluding initial warmup; report dashboard lag separately. NFR-02: reject malformed records, retain failures and retry safely. NFR-03: synthetic data only; local loopback binding, secrets in environment, no raw credentials in logs. NFR-04: reproducible dataset seed, model version and pinned dependencies. NFR-05: tests for all mandatory features. Targets are proposed, not measured.

## UI scope
Overview: throughput, score distribution, alert counts and stream state. Transactions: timestamp, account, amount, channel, risk and reason. Alerts: type, status, risk, evidence. Case detail: investigator, notes, decision and history. Model metrics: evaluation dataset version, confusion matrix, precision, recall, F1 and PR-AUC. Distinguish synthetic labels from investigator decisions.
