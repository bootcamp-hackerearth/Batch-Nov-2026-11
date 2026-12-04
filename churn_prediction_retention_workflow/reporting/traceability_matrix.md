
# Requirements Traceability Matrix
## Retail Customer Churn Prediction & Retention Workflow

## 1. Purpose

This matrix connects the Business Requirements (BR), Functional Requirements (FR), Functional Rules (F), and Acceptance Tests (T) from the original project specification to their implementation and verification status.

## 2. Business Requirements

| Requirement ID | Requirement | Implementation | Verification | Status |
|---|---|---|---|---|
| BR-01 | Churn risk must be scored at least weekly | scoring/score.py | Repeatable scoring workflow; scheduling not implemented | Partially implemented |
| BR-02 | Retention offers selected by customer value and risk reason | journeys/journey_assignment.py | T-05 and offer-selection tests | Implemented |
| BR-03 | Each retention campaign must include a control group | journeys/journey_assignment.py | T-06 | Implemented |

## 3. Functional Requirements

| Requirement ID | Requirement | Implementation | Verification | Status |
|---|---|---|---|---|
| FR-01 | Churn scoring pipeline with explanations | scoring/score.py, models/explain.py | Scoring output and SHAP explanations | Implemented |
| FR-02 | At-risk customer list builder | scoring/score.py | Customer scoring output | Implemented |
| FR-03 | Retention journey with offer selection | journeys/journey_assignment.py | T-05 and journey tests | Implemented |
| FR-04 | Uplift measurement against control groups | journeys/uplift_analysis.py | T-07 | Implemented |

## 4. Functional Rules

| Rule ID | Description | Implementation | Verification | Status |
|---|---|---|---|---|
| F-01 | Churn label based on 90-day inactivity and prior 365-day purchasing activity | features/churn_label.py | T-01 | Implemented |
| F-02 | Generate customer features using historical information available at snapshot date | features/feature_engineering.py | T-02 | Implemented |
| F-03 | Baseline churn rule: recency greater than 60 days and frequency at most 2 | models/baseline.py | T-03 | Implemented |
| F-04 | LightGBM model with chronological train, validation and test periods | models/train_lightgbm.py | Model evaluation and promotion checks | Implemented; promotion failed |
| F-05 | Score active customers and generate top three SHAP reasons | scoring/score.py, models/explain.py | Scoring output inspection | Implemented |
| F-06 | Journey eligibility and offer selection based on churn reason and customer value | journeys/journey_assignment.py | T-05 and offer-selection test | Implemented |
| F-07 | Assign 20% control group with reproducible random seed | journeys/journey_assignment.py | T-06 | Implemented |
| F-08 | Measure 90-day retention uplift and 95% confidence interval | journeys/uplift_analysis.py | T-07 | Implemented |
| F-09 | Limit offer cost to 8% of expected value saved | journeys/offer_cost_guardrail.py | T-08 | Implemented |

## 5. Acceptance Test Traceability

| Test ID | Acceptance Scenario | Test File | Verification Result |
|---|---|---|---|
| T-01 | Churn label definition | tests/test_feature_acceptance.py | Passed |
| T-02 | Future transaction exclusion | tests/test_feature_acceptance.py | Passed |
| T-03 | Baseline churn rule | tests/test_model_acceptance.py | Passed |
| T-04 | Model promotion gate | tests/test_model_acceptance.py | Passed |
| T-05 | Journey eligibility | tests/test_journey_acceptance.py | Passed |
| T-06 | Reproducible control assignment | tests/test_journey_acceptance.py | Passed |
| T-07 | Treatment-control uplift calculation | journeys/test_uplift_analysis.py | Passed |
| T-08 | Offer cost guardrail | journeys/test_offer_cost_guardrail.py | Passed |

## 6. Additional Verification

| Area | Implementation | Result |
|---|---|---|
| Journey assignment | journeys/test_journey_assignment.py | Passed |
| Offer cost validation | journeys/test_offer_cost_guardrail.py | Passed |
| Retention observation windows | journeys/test_uplift_analysis.py | Passed |
| Fairness reporting | reporting/test_fairness_audit.py | Passed |
| Feature acceptance tests | tests/test_feature_acceptance.py | Passed |
| Model acceptance tests | tests/test_model_acceptance.py | Passed |
| Journey acceptance tests | tests/test_journey_acceptance.py | Passed |

## 7. Overall Validation Summary

- Total automated tests: 29
- Passed tests: 29
- Failed tests: 0
- Test execution time: 5.62 seconds
- Model promotion decision: Not approved
- Weekly automated scheduling: Not implemented
- Fairness analysis: Descriptive reporting only

## 8. Known Limitations

1. The LightGBM model did not meet the required 1.10 times baseline top-decile precision promotion threshold.
2. Weekly scoring can be executed, but an automated scheduler has not been demonstrated.
3. Synthetic data has an observed churn rate of approximately 11.12%, below the specification's 15–25% target.
4. Engagement data is static aggregate synthetic data rather than historically snapshot-specific events.
5. Customer IDs recur across chronological splits, so the evaluation is not an independent customer-level holdout.
6. The latest scoring run did not produce customers above the 0.60 journey-entry threshold.
7. Fairness reporting is descriptive and does not establish formal fairness compliance.

## 9. Conclusion

The automated acceptance tests T-01 through T-08 have passed.

The core feature engineering, baseline, model evaluation gate, journey assignment, uplift measurement and offer-cost guardrail logic have corresponding implementations and automated verification.

However, passing software tests does not mean the predictive model is production-approved. The model promotion gate remains unsuccessful, and weekly automated scheduling remains outstanding.
