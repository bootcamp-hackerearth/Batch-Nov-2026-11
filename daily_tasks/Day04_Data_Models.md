# Day 4 – Python Data Models

## Project
Churn Prediction & Retention Workflow (RET-CP-05)

## Objective
To create Python data models for storing customer snapshot features and weekly churn prediction scores using Python dataclasses.

## Tasks Completed

### 1. SnapshotFeature Model
Created `snapshot_feature.py` inside the `features` folder.

Implemented the `SnapshotFeature` class with the following fields:
- customer_id
- snapshot_date
- recency_days
- frequency_365d
- monetary_365d
- avg_basket_365d
- share_discount_orders_90d
- email_open_rate_90d
- app_sessions_30d
- loyalty_points_balance
- label_churn

Used `Decimal` for financial and decimal values and `Optional[bool]` for the churn label, which can be NULL for the latest snapshots.

### 2. Score Model
Created `score.py` inside the `scoring` folder.

Implemented the `Score` class with the following fields:
- customer_id
- score_date
- churn_probability
- reason_1
- reason_2
- reason_3
- model_version

The model stores weekly churn predictions and the top three reasons from SHAP values.

## Testing

Both classes were tested successfully using Python commands.

### SnapshotFeature Test
- Successfully imported the class.
- Created a sample customer snapshot.
- Verified all 11 fields.
- Confirmed that Decimal and None values work correctly.

### Score Test
- Successfully imported the class.
- Created a sample churn prediction.
- Verified all 7 fields.
- Confirmed that Decimal churn probability and three reason fields work correctly.

## Expected Outcome
Both Python data models were created successfully and tested without errors.

## Status
Completed.