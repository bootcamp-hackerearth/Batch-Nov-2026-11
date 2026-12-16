
# Day 24 – Acceptance Tests: Eligibility, Control Assignment, Uplift and Guardrail

## T-05: Eligibility
- Automated customer eligibility acceptance test.
- Customers must meet churn probability, customer value band and marketing consent requirements.
- Silver customers are excluded.
- Customers without marketing consent are excluded.
- Customers below the 0.60 churn probability threshold are excluded.

## T-06: Control Assignment Reproducibility
- Automated reproducibility test using pytest.
- Same customer population and random seed produce identical assignments.
- Verified control group size.
- Verified control customers receive no retention offers.

## T-07: Uplift Example
- Automated uplift calculation acceptance test.
- Treatment: 180 retained out of 1,000 customers.
- Control: 150 retained out of 1,000 customers.
- Treatment retention rate: 0.18.
- Control retention rate: 0.15.
- Expected uplift: 0.030.
- Verified 95% confidence interval.

## T-08: Offer Cost Guardrail
- Automated campaign offer-cost guardrail test.
- Expected value saved: 100,000.
- Maximum allowed offer cost: 8,000.
- Actual offer cost: 9,000.
- Expected guardrail result: false.
- Verified rejection of excessive offer cost.

## Test Results
- Targeted tests: 15 passed.
- Complete project tests: 39 passed.
- Failed tests: 0.

## Test Files
- tests/test_journey_acceptance.py
- journeys/test_uplift_analysis.py
- journeys/test_offer_cost_guardrail.py
