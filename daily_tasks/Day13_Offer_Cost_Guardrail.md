# Day 13 – Offer Cost Guardrail (F-09)

## 1. Objective

Implement the offer cost guardrail to ensure that the total cost of retention offers does not exceed 8% of the expected value saved from treated customers.

## 2. Business Requirement

According to F-09:

- Total offer cost per campaign must not exceed 8% of expected value saved.
- Expected value saved is calculated as the sum of each treated customer's churn probability multiplied by their 12-month spend.
- Control customers are excluded from this calculation.

## 3. Implementation

Created:

`journeys/offer_cost_guardrail.py`

Implemented the following functions:

- `prepare_treated_customers()` – identifies treatment customers and calculates their 12-month spend using transaction history before their journey entry date.
- `evaluate_offer_cost_guardrail()` – calculates expected value saved, the maximum permitted offer cost, and whether the campaign passes the guardrail.
- `validate_t08()` – validates the T-08 acceptance scenario.

## 4. Guardrail Formula

Expected Value Saved:

`sum(churn_probability × customer_12_month_spend)`

Maximum Allowed Offer Cost:

`Expected Value Saved × 0.08`

The campaign passes when:

`Total Offer Cost <= Maximum Allowed Offer Cost`

## 5. T-08 Acceptance Test

| Metric | Expected result |
|---|---:|
| Total offer cost | $9,000 |
| Expected value saved | $100,000 |
| Guardrail percentage | 8% |
| Maximum allowed cost | $8,000 |
| Guardrail status | False |

**Result: PASSED**

The campaign is correctly rejected because its offer cost exceeds the permitted limit.

## 6. Project Data Validation

Tested the implementation using five customers from the project's scoring dataset and their actual transaction history.

| Metric | Result |
|---|---:|
| Customers tested | 5 |
| Simulated offer cost | $100.00 |
| Expected value saved | $23,542.70 |
| Maximum allowed cost | $1,883.42 |
| Actual cost percentage | 0.425% |
| Guardrail status | True |

**Result: PASSED**

This was a sample calculation using project data, not an actual retention campaign.

## 7. Automated Testing

Created:

`journeys/test_offer_cost_guardrail.py`

Seven automated tests were executed successfully:

1. Reject excessive offer cost.
2. Accept cost exactly at the permitted limit.
3. Accept cost below the permitted limit.
4. Reject negative offer cost.
5. Reject invalid churn probability.
6. Reject duplicate treated customers.
7. Exclude control customers from expected value calculations.

**Test execution:** `7 passed in 1.75s`

## 8. Conclusion

The Day 13 offer cost guardrail implementation satisfies the F-09 business requirement and passes the T-08 acceptance scenario. The implementation also passed seven automated tests and a sample calculation using project transaction and scoring data.

Actual campaign performance and offer costs have not yet been evaluated because no real eligible retention campaign has been executed.