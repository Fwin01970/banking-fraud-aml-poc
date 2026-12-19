# Test Plan & Acceptance Criteria

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

All tests are planned; no implementation or execution has occurred.

| ID | Test | Expected result | Owner |
|---|---|---|---|
| T01 | Valid event and live stream (FR-01) | Persist once, visible in feed | Shrinath |
| T02 | Duplicate, invalid amount, missing account | No duplicate score; rejection captured | Shrinath |
| T03 | Time-window boundaries, no history, late event | Correct features; late event flagged | Shrinath |
| T04 | Model inference (FR-02/03) | Finite score, version, reasons | Monesh |
| T05 | Score boundary values .30/.60/.85 | Exact category per DOC-09 | Monesh |
| T06 | Rule fires despite low ML score (FR-04) | Separate alert with reason | Monesh |
| T07 | AML positive/negative fixtures (FR-08) | Expected alert/evidence; negative control no intended hit | Monika |
| T08 | Dashboard filters and live feed (FR-05) | Correct records and counts | All |
| T09 | Case open/review/close (FR-06) | Evidence and append-only audit | Monika |
| T10 | Invalid state/stale version | 409; no partial audit/update | Monika |
| T11 | DB failure and retry | Atomic rollback and no double-count | All |
| T12 | Model unavailable | Startup/readiness failure; no fake scores | Monesh |
| T13 | Held-out evaluation | DOC-09 metrics and leakage checks | Monesh |
| T14 | 5 events/sec for 10 min | Report loss, p95 latency, lag vs DOC-02 | All |
| T15 | Fresh machine setup | Follow README without Docker | Shrinath |
| T16 | Secrets and synthetic data check | No credentials or real customer data in repo/logs | All |

## Execution
Unit tests use fixtures and fake repositories. Integration tests use isolated PostgreSQL test DB, queue adapter, and Kafka only if available. E2E test starts simulator and UI, validates transaction-to-case workflow. Use pytest -q and record command, commit, environment, pass/fail and evidence paths. Never run destructive tests on shared DB. Release gate: all mandatory feature tests pass, proposed ML and latency targets measured (any miss explicitly accepted by sponsor), demo rehearsed, no unresolved critical defects. Bug severity: critical data loss/security; high broken core workflow; medium degraded feature; low cosmetic. Record actual results separately.
