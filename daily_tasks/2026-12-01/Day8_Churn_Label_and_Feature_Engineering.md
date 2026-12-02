# Day 8 – Churn Label and Feature Engineering

## 1. Objective

The objective of Day 8 is to implement:

- F-01: Churn Label Calculation
- F-02: Customer Feature Engineering

These implementations help identify customers who are likely to stop purchasing and generate historical customer features for machine learning.

## 2. F-01 – Churn Label Calculation

A customer is considered churned at snapshot date D when:

1. The customer made at least one purchase during the 365 days before D.
2. The customer made no purchases during the 90 days after D.

The implementation is available in:

`features/churn_label.py`

### Implementation logic

- Convert purchase dates into datetime format.
- Identify purchases within the previous 365 days.
- Identify purchases within the following 90 days.
- Customers with historical purchases but no purchases in the future observation window receive `label_churn = True`.
- Customers who purchase during the future window receive `label_churn = False`.

### Test – T-01

Snapshot date: 2026-01-01

| Customer | Purchase date | Expected result |
|---|---|---|
| C001 | 2025-09-23 | Churned |
| C002 | 2025-09-23 and 2026-02-15 | Not churned |

The test verified that the churn label was calculated using the historical and future purchase windows.

## 3. F-02 – Customer Feature Engineering

The implementation is available in:

`features/feature_engineering.py`

The function `calculate