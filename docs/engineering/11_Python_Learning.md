# Python Learning Roadmap

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

## Shared foundation (week 1)
Each member writes a small script without copying a complete solution: read JSON, validate fields, calculate a value, handle exceptions, log output and add pytest assertions. Learn variables, lists/dicts, loops, functions, modules, type hints, dataclasses/Pydantic, virtual environments, Git and debugging.

| Member | Week 2 practical exercise | Week 3 practical exercise | Evidence |
|---|---|---|---|
| Shrinath | Generate events; calculate rolling counts; reject duplicates | Async producer/consumer and SQLAlchemy transaction | Simulator, feature tests, recovery demonstration |
| Monesh | Pandas EDA, train/test split, fit classifiers and compute metrics | Serialize model, score event, explain and test rules | Notebook or script, metrics, score tests |
| Monika | Filter historical transfers and detect sequence patterns | FastAPI routes, SQLAlchemy case updates and audit tests | Detector, API tests, case demo |

Week 4: each member reads another module, fixes one bug, writes one integration test and explains a function line by line. Use AI for explanations and debugging assistance, not as a substitute for understanding. Practice error cases: malformed JSON, no history, DB unavailable, stale update, missing model. Learning gate: each person can run their module, modify a condition, explain inputs/outputs and troubleshoot a failed test. Keep a learning log with concept, exercise, code path and reviewer feedback.
