# Database Design & ERD

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

PostgreSQL proposed. All timestamps timestamptz; currency amounts numeric(18,2); UUID primary keys unless noted. Foreign keys restrict deletion of evidence.

| Table | Key fields and constraints |
|---|---|
| customers | customer_id PK, segment text |
| accounts | account_id PK, customer_id FK, account_type text, currency char(3) |
| transactions | transaction_id PK, source_account_id FK, destination_account_id nullable FK, occurred_at, ingested_at, amount numeric CHECK >0, currency, channel, device_id, country |
| transaction_features | transaction_id PK/FK, feature_version, features jsonb, computed_at |
| fraud_scores | transaction_id PK/FK, model_version, score numeric CHECK 0..1, risk_category, reasons jsonb, scored_at |
| alerts | alert_id PK, fingerprint UNIQUE, transaction_id FK, type, risk_category, rule_id nullable, reasons jsonb, created_at |
| alert_evidence | alert_id FK, transaction_id FK, composite PK |
| cases | case_id PK, alert_id FK UNIQUE, status, assigned_to, decision nullable, notes, version integer, updated_at |
| audit_events | audit_id PK, case_id FK, actor, action, old_state jsonb, new_state jsonb, occurred_at |
| rejected_events | rejection_id PK, event_id nullable, error_code, payload jsonb, created_at |
| model_registry | model_version text PK, feature_version, dataset_version, artifact_hash, metrics jsonb |

## ER relationships
```
customers 1 --- N accounts 1 --- N transactions
transactions 1 --- 1 transaction_features
transactions 1 --- 1 fraud_scores
transactions 1 --- N alerts
alerts N --- N transactions (alert_evidence)
alerts 1 --- 0..1 cases 1 --- N audit_events
model_registry 1 --- N fraud_scores (model_version FK)
```
Indexes: transactions(source_account_id, occurred_at), transactions(destination_account_id, occurred_at), alerts(created_at, type), cases(status, updated_at). Risk and status CHECK constraints match DOC-08. Store synthetic ground truth in separate training files, not runtime transactions. Migration order: customers/accounts, transactions, registry/features/scores, alerts/evidence, cases/audit/rejections. Use a migration tool or versioned SQL; seed synthetic accounts before streaming. Test uniqueness, FK constraints and rollback. Store fingerprints from canonical type/rule/evidence IDs; do not rely on random UUID for deduplication.
