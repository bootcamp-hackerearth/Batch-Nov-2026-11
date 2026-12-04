
# Day 15 - Final Validation and Project Completion

## 1. Project Overview

**Project:** Retail Customer Churn Prediction & Retention Workflow

**Project ID:** RET-CP-05

**Objective:** Develop an end-to-end machine learning workflow to identify customers at risk of churning, explain churn predictions, create targeted retention journeys and measure campaign effectiveness.

## 2. Day 15 Objectives

- Execute the complete automated test suite.
- Validate acceptance criteria T-01 through T-08.
- Review model promotion logic.
- Complete requirements traceability.
- Update project documentation.
- Prepare operational instructions.
- Perform final Git repository validation.

## 3. Automated Testing Results

Full test command:

```powershell
python -m pytest .\churn_prediction_retention_workflow -v
```

Final recorded result:

```text
29 passed in 5.62s
```

| Test Category | Result |
|---|---|
| Churn label and feature acceptance | Passed |
| Baseline and model promotion tests | Passed |
| Journey eligibility and assignment | Passed |
| Uplift measurement | Passed |
| Offer cost guardrail | Passed |
| Fairness audit | Passed |

**Total:** 29 passed, 0 failed.

## 4. TDD Acceptance Criteria

| Test ID | Description | Result |
|---|---|---|
| T-01 | Churn label rule | Passed |
| T-02 | Future data leakage prevention | Passed |
| T-03 | Baseline churn rule | Passed |
| T-04 | Model promotion gate | Passed |
| T-05 | Retention journey eligibility | Passed |
| T-06 | Reproducible control assignment | Passed |
| T-07 | Retention uplift calculation | Passed |
| T-08 | Offer cost guardrail | Passed |

## 5. Model Evaluation

Latest recorded model evaluation:

| Metric | Result |
|---|---:|
| Test ROC-AUC | 0.7084 |
| Average Precision | 0.2781 |
| Model top-decile precision | 0.3499 |
| Baseline top-decile precision | 0.3804 |
| Required precision | 0.4184 |
| Promotion lift | 0.9199 |

**Promotion decision: NOT APPROVED**

The model did not achieve the required 1.10 times baseline top-decile precision.

The promotion gate correctly prevents the current model from being treated as production-approved.

## 6. Scoring Validation

Latest recorded scoring output:

- Active customers scored: 17,672
- Average churn probability: 0.1443
- Maximum churn probability: approximately 0.1794
- Customers crossing the 0.60 journey threshold: 0

The scoring workflow generated customer-level churn probabilities and explanation fields.

## 7. Retention Journey Validation

The journey workflow validates:

- Minimum churn probability of 0.60.
- Gold or Platinum customer value band.
- Marketing consent.
- Treatment and control assignment.
- Reproducible random allocation.
- No retention offer for control customers.

Synthetic acceptance-test data confirmed the expected assignment behaviour.

## 8. Uplift and Cost Validation

### Uplift

T-07 verified:

- Treatment retention: 18%.
- Control retention: 15%.
- Uplift: 3 percentage points.
- 95% confidence interval: approximately -0.25% to 6.25%.

### Cost Guardrail

T-08 verified:

- Expected value saved: $100,000.
- Maximum permitted offer cost: $8,000.
- Actual offer cost: $9,000.
- Guardrail result: Failed, as expected.

## 9. Documentation Completed

| Deliverable | Location | Status |
|---|---|---|
| Project README | README.md | Completed |
| Requirements traceability matrix | reporting/traceability_matrix.md | Completed |
| Operational runbook | RUNBOOK.md | Created |
| Day 15 final validation report | daily_tasks/Day15_Final_Validation.md | Created |

## 10. Known Limitations

1. Synthetic churn rate is approximately 11.12%, below the TDD target of 15–25%.
2. Engagement data uses static aggregate synthetic information.
3. Customer IDs recur across chronological dataset splits.
4. The current LightGBM model failed the promotion threshold.
5. No customers crossed the 0.60 scoring threshold in the latest scoring run.
6. Automated weekly scheduling has not been implemented.
7. Fairness analysis is descriptive rather than a formal fairness certification.
8. Production marketing integrations have not been implemented.

## 11. Demonstration Sequence

The following sequence can be used to demonstrate the project:

1. Introduce the business problem and project objectives.
2. Explain synthetic data generation and validation.
3. Demonstrate churn labelling and feature engineering.
4. Explain the baseline churn prediction rule.
5. Demonstrate LightGBM training and chronological evaluation.
6. Explain the model promotion decision.
7. Show customer scoring and SHAP explanations.
8. Demonstrate retention journey eligibility.
9. Explain treatment and control group assignment.
10. Demonstrate uplift measurement.
11. Explain the offer cost guardrail.
12. Show fairness reporting.
13. Execute the complete automated test suite.
14. Present the traceability matrix and known limitations.

## 12. Final Validation Summary

| Area | Final Status |
|---|---|
| Data generation and validation | Implemented |
| Churn labelling | Implemented |
| Feature engineering | Implemented |
| Baseline model | Implemented |
| LightGBM model | Implemented |
| Model promotion gate | Implemented; current model not promoted |
| Customer scoring | Implemented |
| SHAP explanations | Implemented |
| Retention journeys | Implemented |
| Control group assignment | Implemented |
| Uplift analysis | Implemented |
| Offer cost guardrail | Implemented |
| Fairness audit | Implemented |
| Automated acceptance tests | 29 passed |
| README | Completed |
| Traceability matrix | Completed |
| Runbook | Created |

## 13. Conclusion

The Retail Customer Churn Prediction & Retention Workflow has completed its recorded Day 15 automated validation.

All 29 tests passed, including the eight TDD acceptance scenarios.

The project demonstrates the complete workflow from synthetic data preparation and feature engineering to machine learning, customer scoring, explainability, retention experimentation and business impact measurement.

The current predictive model has not passed the promotion gate. Additional model improvement, automated scheduling and production integration are required before production deployment.

**Day 15 validation: Automated test suite passed.**
