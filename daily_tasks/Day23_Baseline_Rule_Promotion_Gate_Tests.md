
# Day 23 – Baseline Rule and Promotion Gate Acceptance Tests

## T-03: Baseline Rule
- Automated baseline churn prediction test using pytest.
- Customer with recency_days = 75 and frequency_365d = 2 predicts churn = true.
- Customer with recency_days = 50 predicts churn = false.
- Customer with frequency_365d = 3 predicts churn = false.

## T-04: Promotion Gate
- Automated model promotion gate tests using pytest.
- Model precision 0.31 and baseline precision 0.28: Accepted.
- Model precision 0.29 and baseline precision 0.28: Rejected.
- Zero baseline precision: Promotion rejected.

## Test Results
- Total tests: 4
- Passed: 4
- Failed: 0

## Test File
tests/test_model_acceptance.py