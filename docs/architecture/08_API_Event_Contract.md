# API & Event Contract

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

Version 1; JSON over HTTP; all timestamps UTC. Proposed sample event (IDs shown as UUID strings):
```json
{"schema_version":1,"transaction_id":"00000000-0000-4000-8000-000000000001","source_account_id":"00000000-0000-4000-8000-000000000002","destination_account_id":null,"occurred_at":"2026-12-16T06:00:00Z","amount":"1250.00","currency":"INR","channel":"CARD","device_id":"dev-001","country":"IN"}
```
FeatureVector: transaction_id, feature_version, amount_ratio, count_10m, new_device, country_change, channel_rarity, history_count, hour. FraudScore: transaction_id, model_version, score, risk_category, reasons (array of {signal, value, contribution}), scored_at. Alert: alert_id, fingerprint, transaction_id, type (ML_FRAUD/FRAUD_RULE/AML), risk_category (LOW/MEDIUM/HIGH/CRITICAL), rule_id nullable, reasons, supporting_transaction_ids, created_at. Case: case_id, alert_id, status (OPEN/IN_REVIEW/CLOSED), assigned_to, decision (DISMISSED/ESCALATED/SUSPECTED or null), notes, version.

| Method & path | Behavior |
|---|---|
| GET /health | Readiness of DB, model and stream |
| POST /api/v1/transactions | Validate and enqueue event; 202 accepted, not scored yet |
| GET /api/v1/transactions | Paginated feed with optional risk filter |
| GET /api/v1/transactions/{id} | Transaction and score details |
| GET /api/v1/alerts | Filter by type, risk, time, case status |
| GET /api/v1/alerts/{id} | Alert and evidence |
| POST /api/v1/cases | Create case for alert; return existing case if already present |
| GET /api/v1/cases/{id} | Case and audit history |
| PATCH /api/v1/cases/{id} | Update status/decision with expected version and actor |
| GET /api/v1/metrics | Stream counts and offline model metrics |

Error body: {code, message, request_id}. 422 invalid schema, 404 missing resource, 409 stale case version/invalid state transition, 503 unavailable dependency or full queue. Pagination limit default 50 max 200, offset default 0, stable sort by timestamp and ID. Local demo actor identifier is not production authentication. Kafka topic proposed: banking.transactions.v1; key source_account_id; serialize JSON UTF-8; queue adapter uses same event object. Reject unknown schema versions. Contract changes require all three reviewers and fixture updates.
