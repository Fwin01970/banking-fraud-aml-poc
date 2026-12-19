# Low-Level Design (LLD)

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

## Repository and interfaces
```
ingestion/ simulator.py validator.py features.py stream.py
fraud_detection/ train.py score.py rules.py evaluate.py
aml_detection/ patterns.py cases.py
shared/ schemas.py config.py repositories.py
backend/ main.py pipeline.py routes.py
frontend/   database/   tests/   scripts/   data/   models/
```
| Function / class | Input -> output | Owner |
|---|---|---|
| generate_event | scenario, RNG -> TransactionEvent | Shrinath |
| validate_event | dict -> TransactionEvent or validation error | Shrinath |
| build_features | event, prior history -> FeatureVector | Shrinath |
| EventAdapter.publish / consume | event -> delivery | Shrinath |
| train_model | labeled features -> artifact + metrics | Monesh |
| score_transaction | FeatureVector -> FraudScore | Monesh |
| evaluate_rules | event, features -> list of Alert | Monesh |
| detect_aml | event, history -> list of Alert | Monika |
| create_case | alert ID, actor -> Case | Monika |
| record_decision | case ID, decision, version -> Case + AuditEvent | Monika |

## Pipeline pseudocode
```
validate event; reject if invalid
begin database transaction
  insert transaction ID; if duplicate, exit successfully
  fetch committed history strictly before event timestamp
  calculate feature vector
  score using loaded model; evaluate independent fraud rules
  evaluate AML against prior history plus current event
  persist features, score and deduplicated alerts
commit; acknowledge delivery
on failure: rollback, retry or record failure
```
Use Decimal for currency and timezone-aware UTC datetime. Handle missing history via explicit feature flags; never use the current event in historical baselines. Distinguish validation failures from transient DB failures. ML artifact missing or incompatible: mark scoring unavailable; never substitute a fabricated zero score. For the initial pipeline, fail startup if artifact missing. Case transitions: OPEN -> IN_REVIEW -> CLOSED; closing requires decision and notes, optimistic version check; append audit atomically. Use pytest fixtures and fake repositories to test independently.
