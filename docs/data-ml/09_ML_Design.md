# Machine Learning Design

**Version:** 0.1 | **Status:** Draft for team and management review | **Prepared by:** Monesh Satav (documentation owner) | **Date:** 16 December 2026

**Basis:** Core Banking PoC(1).docx, PoC 5, pp. 5–6; Banking_Fraud_AML_PoC_Team_Plan.docx. Technical details, thresholds and AML scenarios are proposed unless explicitly identified as source requirements. No implementation or test execution is claimed.

## Objective
Supervised binary classification is primary. Train logistic regression baseline and random forest candidate using scikit-learn; select by held-out validation performance and explainability. Optional IsolationForest comparison is not a mandatory dependency.

## Training pipeline
1. Generate versioned synthetic history and independent labels. 2. Compute historical features in chronological order using shared code. 3. Split events chronologically 60/20/20 for train/validation/test; earlier history may seed later features, but never future data. 4. Fit preprocessing on training only; use Pipeline and class weighting where applicable. 5. Tune model and decision threshold on validation only. 6. Evaluate once on untouched test; save metrics and artifact hash. Use a separate calibration subset within training if probability calibration is needed. No label, scenario ID, investigator decision, future transaction or alert outcome as feature.

## Risk and alert policy (proposed)
LOW [0,.30); MEDIUM [.30,.60); HIGH [.60,.85); CRITICAL [.85,1]. Generate ML alert at >=.60 initially; tune only on validation and freeze versioned bands before test. Rule alerts independent; a rule may have HIGH severity even when model risk is LOW. AML severity independent. Do not overwrite ML score with rule severity. Model scores are synthetic estimates, not validated real-world probabilities.

## Evaluation
Report precision TP/(TP+FP), recall TP/(TP+FN), F1, PR-AUC (average precision), confusion matrix, class prevalence and calibration (Brier score). Proposed synthetic acceptance: recall >=0.80 and precision >=0.50 at frozen threshold, PR-AUC above prevalence baseline. If unmet, document failure and revise training with a fresh test set rather than hiding results. Evaluate by scenario and review false positives. Report latency and missing-score counts.

## Explanations & lifecycle
For logistic regression show signed feature contributions to log-odds; for tree model use SHAP if supported, otherwise clearly label feature-based reason codes as heuristics, not causal attributions. Save model with joblib from trusted local training only; never load untrusted artifacts. Manifest includes feature schema, training seed, dependency versions, threshold, metrics and SHA-256. Validate feature version on startup. No automatic retraining or payment blocking.
