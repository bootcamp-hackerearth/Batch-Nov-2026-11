
# Operational Runbook
## Retail Customer Churn Prediction & Retention Workflow

## 1. Purpose

This runbook explains how to set up, execute, validate and operate the retail customer churn prediction and retention workflow.

It is intended for developers, data scientists and project maintainers.

## 2. Prerequisites

Install the following:

- Python 3.10 or later, compatible with the project's dependencies
- Visual Studio Code
- Git
- PowerShell
- Required Python libraries

Run all commands from the repository root unless stated otherwise.

## 3. Project Setup

### Step 1: Navigate to the repository

```powershell
cd C:\Users\barat\Downloads\Batch-Nov-2026-11
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 3: Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, use this command for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

Install the packages required by the project:

```powershell
python -m pip install pandas numpy scikit-learn lightgbm shap matplotlib seaborn pytest
```

## 4. Data Generation and Validation

Move into the project directory:

```powershell
cd .\churn_prediction_retention_workflow
```

Generate the synthetic transaction dataset:

```powershell
python -m data.generated_data
```

Validate the generated transaction data:

```powershell
python -m data.validate_data
```

Generate engagement data:

```powershell
python -m data.engagement_data
```

Validate engagement data:

```powershell
python -m data.validate_engagement
```

Prepare the modelling dataset:

```powershell
python -m data.prepare_dataset
```

## 5. Feature Engineering and Baseline

Feature engineering and churn labelling are implemented in:

- `features/churn_label.py`
- `features/feature_engineering.py`

The baseline model is implemented in:

- `models/baseline.py`

The baseline churn rule is:

```python
recency_days > 60 and frequency_365d <= 2
```

Refer to the module implementations and acceptance tests when validating these components.

## 6. Model Training

Run the LightGBM training workflow:

```powershell
python -m models.train_lightgbm
```

The training workflow:

1. Loads the prepared dataset.
2. Creates chronological training, validation and test splits.
3. Trains the LightGBM classifier.
4. Evaluates model performance.
5. Calculates top-decile precision.
6. Compares performance against the baseline.
7. Applies the promotion gate.
8. Records model evaluation and registry information.

**Production restriction:** Do not promote the current model. Its recorded evaluation did not satisfy the required promotion threshold.

## 7. Model Explainability

The explanation implementation is located at:

```text
models/explain.py
```

SHAP is used to identify the most influential features behind customer predictions.

Refer to the module's implementation for the supported execution interface.

## 8. Customer Scoring

The scoring workflow is located at:

```text
scoring/score.py
```

It supports two modes:

- `experimental`
- `production`

Run experimental scoring:

```powershell
python -m scoring.score --mode experimental
```

Production scoring:

```powershell
python -m scoring.score --mode production
```

Production scoring is blocked when the model registry does not mark the model as promoted.

The scoring output contains customer identifiers, churn probabilities, top three reasons, model version and scoring metadata.

## 9. Retention Journey Assignment

Journey assignment is implemented in:

```text
journeys/journey_assignment.py
```

The workflow checks:

- Churn probability of at least 0.60.
- Gold or Platinum customer value band.
- Marketing consent.

Eligible customers are assigned to treatment or control groups.

The configured control percentage is 20%, using random seed 42.

Control customers must not receive retention offers.

## 10. Uplift Measurement

The implementation is located at:

```text
journeys/uplift_analysis.py
```

The workflow measures customer retention during the 90 days after journey entry.

It calculates:

- Treatment retention rate.
- Control retention rate.
- Retention uplift.
- Standard error.
- 95% confidence interval.

Incomplete observation windows are rejected.

## 11. Offer Cost Guardrail

The implementation is located at:

```text
journeys/offer_cost_guardrail.py
```

The campaign cost limit is:

```text
Maximum Offer Cost = 8% × Expected Value Saved
```

Campaigns exceeding this limit fail the cost guardrail.

## 12. Fairness Reporting

The fairness audit is located at:

```text
reporting/fairness_audit.py
```

It provides descriptive group-level reporting across the configured demographic and customer-value attributes.

The report should not be interpreted as formal fairness certification.

## 13. Automated Testing

Run the entire test suite from the repository root:

```powershell
python -m pytest .\churn_prediction_retention_workflow -v
```

The latest recorded result:

```text
29 passed in 5.62s
```

Acceptance coverage includes T-01 through T-08.

## 14. Troubleshooting

### Python module not found

Confirm that the terminal is running from the repository root and that the required packages are installed.

### Virtual environment activation fails

Use:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Activate the environment again.

### Model promotion fails

Check the test top-decile precision against the baseline.

The model must achieve at least 1.10 times baseline top-decile precision.

Do not bypass the promotion gate.

### No customers enter retention journeys

Check:

- Churn probability threshold.
- Customer value band.
- Marketing consent.
- Availability of eligible customers.

A zero-customer result is possible when no scored customers meet all eligibility conditions.

### Incomplete retention measurement

Wait until all assigned customers have a complete 90-day observation window before calculating campaign retention.

## 15. Operational Limitations

- Data is synthetic and intended for project demonstration.
- Automated weekly scheduling has not been implemented.
- The current model has not passed its promotion gate.
- Historical engagement events are not fully modelled.
- Production marketing integrations are not implemented.
- Fairness analysis is descriptive.

## 16. Operational Checklist

Before running the workflow:

- [ ] Confirm Python environment.
- [ ] Install required dependencies.
- [ ] Generate or verify input datasets.
- [ ] Validate transaction and engagement data.
- [ ] Prepare modelling data.
- [ ] Execute model training when required.
- [ ] Review model promotion decision.
- [ ] Run experimental scoring.
- [ ] Verify customer eligibility.
- [ ] Assign treatment and control groups.
- [ ] Measure retention after 90 days.
- [ ] Validate campaign offer costs.
- [ ] Run automated tests.
- [ ] Review fairness reports.

## 17. Final Operational Note

This runbook documents the current project implementation. Production deployment requires additional work, including successful model promotion, automated scheduling, production data integrations, monitoring and operational controls.
