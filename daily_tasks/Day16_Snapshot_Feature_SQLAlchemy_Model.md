# Day 16 – Snapshot Feature SQLAlchemy Model

## Project Focus

Created the MySQL `snapshot_feature` table using SQLAlchemy ORM based on the project data model.

## Tasks Completed

- Created the `SnapshotFeatureModel` Python class.
- Defined the `snapshot_feature` table.
- Configured customer and snapshot date as a composite primary key.
- Defined the required feature columns and their data types.
- Added the churn label field.
- Configured the SQLAlchemy model to work with the project database connection.

## Table Structure

| Column | Data Type |
|---|---|
| customer_id | TEXT |
| snapshot_date | DATE |
| recency_days | INTEGER |
| frequency_365d | INTEGER |
| monetary_365d | NUMERIC(12,2) |
| avg_basket_365d | NUMERIC(12,2) |
| share_discount_orders_90d | NUMERIC(5,4) |
| email_open_rate_90d | NUMERIC(5,4) |
| app_sessions_30d | INTEGER |
| loyalty_points_balance | INTEGER |
| label_churn | BOOLEAN |

## Key Constraints

- `customer_id` and `snapshot_date` form the composite primary key.
- `label_churn` can be NULL for the latest snapshots.
- Feature values must use information available on or before the snapshot date.

## Outcome

Implemented the SQLAlchemy model for storing customer snapshot features in MySQL.