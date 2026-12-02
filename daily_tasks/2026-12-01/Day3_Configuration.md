# Day 3 – Configuration File

**Project ID:** RET-CP-05

**Project Name:** Churn Prediction & Retention Workflow

## 1. Objective

To create a centralized Python configuration file containing the default parameters required for the Churn Prediction & Retention Workflow, based on TDD Section 19.

## 2. Tasks Completed

1. Created `config.py` inside the `churn_prediction_retention_workflow` directory.
2. Defined all seven configuration parameters.
3. Assigned the default values specified in TDD Section 19.
4. Imported the configuration module successfully.
5. Executed a test command to verify all parameter values.

## 3. Configuration Parameters

| Parameter | Default Value | Purpose |
|---|---:|---|
| CHURN_DAYS | 90 | Churn identification window |
| ACTIVE_DAYS | 365 | Active customer lookback period |
| SCORE_THRESHOLD | 0.60 | Churn probability threshold |
| CONTROL_PCT | 20 | Control group percentage |
| GUARDRAIL_PCT | 8 | Offer cost guardrail percentage |
| PROMOTION_LIFT | 1.10 | Required model promotion factor |
| RANDOM_SEED | 42 | Reproducibility of random operations |

## 4. Testing and Validation

Executed the following command:

`python -c "import churn_prediction_retention_workflow.config as c; print(c.CHURN_DAYS, c.ACTIVE_DAYS, c.SCORE_THRESHOLD, c.CONTROL_PCT, c.GUARDRAIL_PCT, c.PROMOTION_LIFT, c.RANDOM_SEED)"`

**Expected Output:**

`90 365 0.6 20 8 1.1 42`

**Actual Result:** The output matched all seven expected parameter values.

## 5. Expected Outcome

A centralized and reusable configuration module that provides consistent default parameters for the churn prediction and retention workflow.

## 6. Day 3 Status

Completed – Configuration file created, imported successfully, and all seven parameters verified.