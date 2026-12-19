# Fraud & AML Use Case Catalogue

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

All scenarios below are proposed synthetic demonstration cases. A flag means review is warranted, not confirmed fraud or money laundering. Amounts and thresholds are illustrative and configurable, not regulatory thresholds.

| ID | Scenario | Detection logic | Expected evidence |
|---|---|---|---|
| F01 | Unusually large purchase | Amount relative to previous customer baseline | Amount ratio; historical mean |
| F02 | Rapid repeated payments | Prior transaction count over 10 minutes | Count and timestamps |
| F03 | New device | Device absent from prior customer history | New-device flag |
| F04 | Unexpected location | Country differs from prior usual country | Country change |
| F05 | Unusual channel | Channel differs from normal usage | Channel rarity |
| F06 | Combined anomaly | ML learns combinations of above features | Score and contributing signals |
| F07 | Supplementary high-value rule | Configured demo amount threshold exceeded | Rule ID and input |
| A01 | Rapid onward movement | Incoming funds followed by outgoing transfer within configured window; compare cumulative amounts | Inbound and outbound IDs |
| A02 | Repeated incoming transfers | Multiple distinct senders to one account in a configured window | Sender count and IDs |
| A03 | Repeated transfers between related accounts | Repeated directed transfers in historical window | Account pair and IDs |
| N01 | Routine purchase | Established device, typical amount and cadence | Low score expected, no rules |
| N02 | Legitimate exceptional purchase | High amount with otherwise familiar behavior | May be flagged; investigator can dismiss |
| N03 | Duplicate event | Same transaction ID re-delivered | No second score or alert |
| N04 | Invalid event | Missing account or invalid amount | Rejection record |

## Scenario fixtures
Create a normal history first, then append deterministic scenario events. For AML positive and negative pairs, vary only the intended pattern; include a legitimate merchant receiving many transfers and a delayed onward transfer. Record expected rule hits and evidence IDs independently of model outputs. Do not define ML labels directly from the same rules used as features. AML rules are a demonstration, not a comprehensive typology catalogue.

## Review
Monesh and Monika approve scenario definitions; Shrinath implements the corresponding synthetic events. Use scenario IDs only in evaluation metadata, never as model inputs.
