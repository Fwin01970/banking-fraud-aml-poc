# Banking Fraud & AML PoC — Documentation Index

This folder contains the project requirements, architecture, data/ML design, engineering plans, governance records and demonstration material. Draft documents remain proposals until the sign-off register is updated.

## Document register

### Governance

- [AGENTS](governance/AGENTS.md)
- [ADLC implementation](governance/15_ADLC_Implementation.md)

### Requirements

- [Business Requirements Document](requirements/01_BRD.md)
- [Product Requirements Document](requirements/02_PRD.md)
- [Use Case Catalogue](requirements/03_Use_Case_Catalogue.md)

### Architecture and contracts

- [High-Level Design](architecture/04_HLD.md)
- [Low-Level Design](architecture/05_LLD.md)
- [Database ERD](architecture/06_Database_ERD.md)
- [API and Event Contract](architecture/08_API_Event_Contract.md)

### Data and ML

- [Synthetic Dataset Specification](data-ml/07_Synthetic_Dataset.md)
- [Machine Learning Design](data-ml/09_ML_Design.md)

### Engineering

- [Development Plan](engineering/10_Development_Plan.md)
- [Python Learning Plan](engineering/11_Python_Learning.md)
- [Test Plan](engineering/12_Test_Plan.md)
- [Setup and Deployment](engineering/13_Setup_Deployment.md)

### Demonstration

- [Management Demonstration Plan](demo/14_Demo_Plan.md)

## Sign-off register
| Decision | Status | Reviewer |
|---|---|---|
| Docker exclusion | Confirmed constraint | Team |
| FastAPI substitution | Pending | Sponsor |
| Kafka availability / queue fallback | Pending | Shrinath / sponsor |
| Shared data and API contracts | Pending | All three |
| Model thresholds and targets | Pending | Monesh / sponsor |
| AML scenarios | Pending | Monika / sponsor |
| Final development scope | Pending | Sponsor |
