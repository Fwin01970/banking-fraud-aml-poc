# Business Requirement Document (BRD)

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

## Business context
Banks process large transaction volumes; static rules alone may miss unusual behavior. The PoC demonstrates earlier identification of potentially fraudulent transactions using machine learning on simulated payments. AML monitoring is an additional proposed workstream, not a regulatory compliance certification.
## Objectives and scope
| ID | Business requirement | Success evidence |
|---|---|---|
| BR-01 | Monitor simulated transactions as they arrive | Live transaction feed |
| BR-02 | Identify potentially fraudulent and unusual payments using ML | Scored normal and suspicious examples; held-out evaluation |
| BR-03 | Complement ML with rules and risk categories | Rule alert and risk classification |
| BR-04 | Enable review of suspicious activity | Evidence, case decisions and audit history |
| BR-05 | Demonstrate multi-transaction AML monitoring | Proposed pattern alerts with linked payments |
| BR-06 | Build Python competency across three members | Each member writes, tests and explains a module |

Stakeholders: management sponsor (scope approval); Shrinath Chate (ingestion); Monesh Satav (ML and documentation); Monika Murugesan (AML and investigation); simulated investigator (dashboard user).

In scope: synthetic customers, accounts and payments; local event processing; scoring; alerts; investigation; dashboard; tests. Out of scope: actual bank integrations, payment blocking, real customer information, automated regulatory reporting, production SLA, sanctions screening and legal compliance certification.

Constraints: 4–5 weeks; Docker unavailable; Kafka/Java access unverified. FastAPI replacing Spring Boot requires approval. Business success means demonstration of all seven source features, not proof of actual fraud reduction.
## Approval
Monesh consolidates documentation; all workstream owners review interfaces. Management approves deviations, scope and proposed targets before development.
