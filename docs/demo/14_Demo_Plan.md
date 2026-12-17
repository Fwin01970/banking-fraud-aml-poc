# Management Demonstration Plan

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

## Objective and sequence (proposed 15 minutes)
| Time | Presenter | Demonstration |
|---|---|---|
| 0–2 min | Monesh | Business problem, AI-first scope, architecture and synthetic-data caveat |
| 2–5 min | Shrinath | Start stream, show validation, duplicate handling and historical features |
| 5–9 min | Monesh | Compare routine and suspicious payment; score, risk, explanation, independent rule alert; show test-set metrics |
| 9–12 min | Monika | Trigger AML pattern, view evidence, open case, record decision and audit |
| 12–14 min | All | Dashboard, end-to-end tests, latency and limitations |
| 14–15 min | Monesh | Summarize outcome and next steps |

## Demo fixtures and evidence
Use deterministic scenarios N01, F06, F07, A01 and N03 from DOC-03. Preload history, record scenario seed and model version, verify model artifact and database. Each member explains one Python function and its test. Show actual metrics, not invented results; distinguish anomaly alerts from confirmed fraud. Demonstrate all seven source features using traceability in DOC-02.

## Rehearsal and contingency
Fresh setup check, service health, model loaded, DB seeded, UI filters and scenario outputs. If Kafka unavailable, disclose queue fallback; if live demo fails, show previously captured test outputs or recording labeled as such. If model targets unmet, show actual metrics and limitation. Do not claim production readiness or regulatory compliance. Save demo script, screenshots, test logs, metrics JSON, commit hash and known issues for sponsor review.
