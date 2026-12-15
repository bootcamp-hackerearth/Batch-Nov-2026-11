# Day 20 – Model Metrics and Customer Score API

## 1. Model Metrics API

**Endpoint:** GET `/api/v1/models/latest/metrics`

Returns the latest registered model's performance metrics.

**Verified Response:**
- AUC Test: 0.5992
- Baseline Precision (Top Decile): 0.3384
- Model Precision (Top Decile): 0.1903

Returns 404 if no model exists.

## 2. Customer Score API

**Endpoint:** GET `/api/v1/customers/{customer_id}/score`

Returns the latest churn probability, three reasons, and score date.

**Verified Customer:** CUST00001

**Response:**
- Churn Probability: 0.175029
- Score Date: 2025-10-01
- Reasons:
  1. Days Since Last Purchase: Increases churn risk
  2. Days Between Last Purchases: Decreases churn risk
  3. Total Spending: Decreases churn risk

Returns 404 for unknown or inactive customers.

## 3. Automated Testing

Created `tests/test_api_day20.py`.

Tests implemented:
- Latest model metrics endpoint.
- Valid customer score endpoint.
- Unknown customer error handling.

## 4. Test Results

Complete project test suite:

- Total tests: 13

- Passed: 13
- Failed: 0

**Status: All tests passed.**