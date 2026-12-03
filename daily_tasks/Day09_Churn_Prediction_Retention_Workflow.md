# Day 9 – Churn Prediction & Retention Workflow

## Objective
Develop the machine learning and retention workflow for predicting customer churn and identifying customers eligible for retention campaigns.

## Tasks Completed

### 1. Customer Data Preparation
- Generated customer and transaction datasets.
- Validated customer records and transaction data.
- Generated customer engagement data.
- Created monthly customer snapshot datasets.
- Engineered historical customer behaviour features.

### 2. Churn Prediction
- Implemented the baseline churn prediction model.
- Implemented LightGBM classification.
- Created chronological training, validation and testing datasets.
- Evaluated model performance using AUC, average precision and top-decile precision.
- Implemented model registration and evaluation outputs.

### 3. Model Explainability
- Implemented SHAP-based model explanations.
- Identified the main features contributing to customer churn predictions.
- Generated customer-level explanation outputs.

### 4. Customer Scoring
- Implemented the weekly customer scoring workflow.
- Generated churn probabilities for active customers.
- Generated the top three SHAP-based reasons for individual predictions.
- Saved customer scoring results.

### 5. Retention Journey Implementation
- Implemented customer journey assignment logic.
- Added Gold and Platinum customer value bands based on historical spending quartiles.
- Added a synthetic marketing consent field for demonstration purposes.
- Implemented the 60% churn probability eligibility threshold.
- Implemented treatment and control group assignment using a fixed random seed.
- Implemented offer selection based on customer churn reasons.

### 6. Testing and Validation
- Executed the journey assignment test successfully.
- Verified customer eligibility conditions.
- Diagnosed why no customers currently qualify for retention journeys.

## Important Findings
- The LightGBM model did not satisfy the required model promotion criteria.
- Test top-decile precision was below the required baseline improvement.
- Current customer churn probabilities are below the 60% retention eligibility threshold.
- No customers currently qualify for retention campaign assignment.
- Model improvement and further validation remain necessary.

## Project Status
The data preparation, model training, explainability, scoring and initial retention journey implementation have been completed. Model improvement, uplift measurement, offer cost guardrails, comprehensive testing and final documentation remain pending.

## Technologies Used
- Python
- Pandas
- NumPy
- LightGBM
- SHAP
- Scikit-learn
- Git and GitHub