# Day 14 – Fairness Audit

## 1. Objective

Evaluate whether the churn prediction model produces different outcomes or performance across customer groups.

The audit examines four attributes:

- Gender
- Age group
- City
- Customer value band

## 2. Metrics evaluated

| Metric | Purpose |
|---|---|
| Customer count | Number of customers in each group |
| Actual churn rate | Historical churn rate within the group |
| Average predicted risk | Average model-predicted churn probability |
| Selection rate | Percentage scoring at or above 0.60 |
| ROC-AUC | Ability to distinguish churners from non-churners |
| Average precision | Precision-recall performance |
| Top-decile precision | Actual churn rate among the highest-risk 10% |

## 3. Audit results

- Total customers audited: **17,672**
- Score date: **2025-10-01**
- Model version: **lightgbm_v1**
- Selection threshold: **0.60**
- All four customer-group attributes were evaluated.

### Key observations

1. Gender groups had similar average predicted risk, with some differences in ROC-AUC and top-decile precision.
2. Age groups showed variations in churn rates and model performance.
3. City-level performance varied, with Bangalore showing the highest top-decile precision among the five cities.
4. Customer value bands showed larger differences in actual churn rates and model performance.
5. No customers reached the 0.60 selection threshold, so every group's selection rate was zero.

## 4. Important interpretation

A zero selection rate across all groups does not prove that the model is fair. It means no customer currently qualifies at the configured threshold.

The audit is descriptive. Differences in group metrics should be investigated further and should not automatically be interpreted as evidence of discrimination.

The customer data is synthetically generated. Customer value bands are based on lifetime spending quartiles, and the demographic information should not be treated as real-world population data.

## 5. Model promotion status

The model remains **not promoted**.

Its test top-decile precision was approximately 0.3499, below the baseline precision of approximately 0.3804 and the required promotion threshold of approximately 0.4184.

Therefore, the fairness audit does not change the existing model promotion decision.

## 6. Testing

All seven automated tests passed.

Tests covered:
- Group metric calculations
- Group attribute coverage
- Selection-rate calculation
- Group-size validation
- Invalid input validation
- Actual project data loading
- Selection-rate validation at the configured threshold

## 7. Output files

- `reporting/fairness_audit.py`
- `reporting/test_fairness_audit.py`
- `reporting/fairness_audit.csv`
- `reporting/fairness_audit_summary.json`

## 8. Conclusion

The fairness audit successfully generated descriptive performance and risk comparisons across customer groups. The results identify areas that may require further investigation, particularly differences across customer value bands.

No fairness pass/fail threshold was specified in the project requirements, so this audit does not claim that the model has passed or failed a formal fairness standard.
