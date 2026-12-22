# RET-CP-05 Churn Dataset Evaluation Summary

- **Dataset:** `RET-CP-05_churn_dataset.sql`
- **Train split:** `<= 2025-12-31` (8353 rows, positive rate `16.29%`)
- **Test split:** `> 2025-12-31` (1180 rows, positive rate `24.15%`)
- **ML backend:** `logistic_regression_fallback`
- **Threshold:** `0.65`
- **Leakage guardrail:** loyalty_account excluded (updated_on=2026-06-01 only, would leak future info).
- **Regime shift note:** Churn rate shifts from ~9-11% (<= 2025-03-31) to ~23-25% (>= 2025-06-30).

| Model | ROC-AUC | PR-AUC | Top-Decile Prec | Precision@0.65 | Recall@0.65 | F1@0.65 | Prob Min | Prob Mean | Prob Max | Share >= 0.65 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BaselineChurnModel | 0.619 | 0.3997 | 0.6695 | 0.8765 | 0.2491 | 0.388 | 0.15 | 0.1981 | 0.85 | 6.86% |
| LightGBMChurnClassifier (logistic_regression_fallback) | 0.8551 | 0.7422 | 0.9322 | 0.9328 | 0.3895 | 0.5495 | 0.0099 | 0.2304 | 0.8648 | 10.08% |

- **R-03 Top-Decile Lift (abs):** `+0.2627` | **Ratio:** `1.3924` | **Passed:** `True`
