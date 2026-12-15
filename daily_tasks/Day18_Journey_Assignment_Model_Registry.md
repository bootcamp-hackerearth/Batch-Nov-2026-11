# Day 18 – Journey Assignment and Model Registry

## Project Focus

Created the MySQL `journey_assignment` and `model_registry` tables using SQLAlchemy ORM.

## Tasks Completed

### 1. Journey Assignment Model

- Created the `JourneyAssignmentModel` Python class.
- Defined the `journey_assignment` table.
- Added campaign and customer identification fields.
- Added treatment and control group information.
- Added the offer code field.
- Added the journey entry date.
- Added the 90-day retention outcome field.

**Table Structure**

| Column | Data Type |
|---|---|
| campaign_id | TEXT |
| customer_id | TEXT |
| group | TEXT |
| offer_code | TEXT |
| entered_at | DATE |
| retained_90d | BOOLEAN |

**Key Constraints**

- `campaign_id` and `customer_id` form the composite primary key.
- `group` must be either `treatment` or `control`.
- `offer_code` can be NULL for control group members.
- `retained_90d` is populated after the 90-day measurement period.

### 2. Model Registry

- Created the `ModelRegistryModel` Python class.
- Defined the `model_registry` table.
- Added model version information.
- Added training timestamp and evaluation metrics.
- Added feature information and model artifact path.

**Table Structure**

| Column | Data Type |
|---|---|
| model_version | TEXT |
| trained_at | TIMESTAMP |
| auc_test | NUMERIC(5,4) |
| precision_top_decile | NUMERIC(5,4) |
| features | JSON |
| file_path | TEXT |

**Key Constraints**

- `model_version` is the primary key.
- Model evaluation metrics are stored for tracking model performance.
- The model artifact path identifies the saved model file.

## Outcome

Implemented both SQLAlchemy models to support retention journey tracking and model version management.