# Day 17 – Score SQLAlchemy Model

## Project Focus

Created the MySQL `score` table using SQLAlchemy ORM to store weekly customer churn predictions.

## Tasks Completed

- Created the `ScoreModel` Python class.
- Defined the `score` database table.
- Added the customer identification and score date fields.
- Added the churn probability field.
- Added three explanation fields based on SHAP values.
- Added model version information.
- Configured the model using the project's SQLAlchemy database connection.

## Table Structure

| Column | Data Type |
|---|---|
| customer_id | TEXT |
| score_date | DATE |
| churn_probability | NUMERIC(5,4) |
| reason_1 | TEXT |
| reason_2 | TEXT |
| reason_3 | TEXT |
| model_version | TEXT |

## Key Requirements

- Store the churn probability for each scored customer.
- Store the top three prediction reasons from SHAP values.
- Maintain the model version used for scoring.
- Support weekly customer churn scoring.

## Outcome

Implemented the SQLAlchemy model for storing weekly customer churn scores and their explanations.