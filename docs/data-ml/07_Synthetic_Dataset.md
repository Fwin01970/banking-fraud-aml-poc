# Synthetic Dataset Specification

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

## Proposed generation plan
Generate 1,000 synthetic customers, 1,200 accounts and 100,000 transactions across 90 simulated days using seed 42. Start with approximately 2% injected fraud labels (not a real-world prevalence estimate). Generate distinct held-out scenario fixtures. Use INR only initially; no real names, account numbers or personal data.

| Field | Type / domain | Purpose |
|---|---|---|
| transaction_id | UUID | Idempotency |
| source_account_id | UUID | Payer and historical profile |
| destination_account_id | UUID or null | Internal transfer / external merchant |
| occurred_at | UTC ISO timestamp | Event-time history |
| amount | Positive decimal string | Payment value |
| currency | INR | Currency consistency |
| channel | UPI/CARD/TRANSFER/ATM | Behavior feature |
| device_id | Synthetic identifier | Device novelty |
| country | ISO two-letter code | Location feature |
| fraud_label | 0/1, offline only | Training target |
| scenario_id | Offline string | Evaluation grouping |

Files: customers.csv, accounts.csv, transactions.csv, labels.csv, scenario_fixtures.jsonl, dataset_manifest.json (seed, version, row counts, hashes, period). Join labels by transaction ID only offline. Generate account-level profiles with different spending baselines, locations, devices and payment frequencies. Inject mixed anomalous behavior, including legitimate unusual payments and fraud without obvious single-rule triggers; avoid making fraud labels deterministic from one feature.

## Feature definitions
amount_ratio = amount / max(prior mean amount, 1); count_10m = count of prior source payments in preceding 10 minutes; new_device = not seen previously; country_change = different from modal prior country; channel_rarity = 1 minus prior channel share; history_count = number of prior payments; hour = UTC hour. Prior history limited to 30 days except count_10m. For no history use ratio=1, novelty flags=0, rarity=0 and history_count=0. Use same feature code for offline and live scoring.

## Quality gates
Unique IDs, valid foreign keys, positive amounts, UTC timestamps, reproducible manifest, no label fields in runtime payloads, chronological order in fixtures. Report class balance per split and scenario. Shrinath owns generation; Monesh reviews label/feature leakage; Monika reviews AML evidence.
