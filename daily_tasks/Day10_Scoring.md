# Day 10 – F-05 Weekly Customer Scoring

## Objective
Implement a customer scoring workflow that predicts churn probabilities for all active customers and stores the top three SHAP explanations.

## Tasks Completed

### 1. Active Customer Identification
- Loaded the customer snapshot dataset.
- Selected the latest available snapshot.
- Identified active customers using frequency_365d >= 1.
- Ensured duplicate customer records were not included.

### 2. Churn Probability Scoring
- Loaded the trained LightGBM model.
- Generated churn probabilities using predict_proba().
- Implemented customer-level scoring.

### 3. SHAP Explainability
- Implemented TreeExplainer.
- Generated SHAP values for scored customers.
- Stored the top three contributing feature explanations.
- Preserved the direction of each SHAP contribution.

### 4. Model Governance
- Retrieved model version from the model registry.
- Implemented experimental and production scoring modes.
- Prevented production scoring when the model has not been approved.

### 5. Historical Scoring
- Saved the latest results to weekly_customer_scores.csv.
- Added timestamped historical scoring files.
- Recorded scoring date, model version and scoring mode.

### 6. Validation Results
- Total customers scored: 17,672
- Active customers: 17,672
- Missing values: 0
- Duplicate customers: 0
- Model version: lightgbm_v1
- Scoring mode: experimental
- Average churn probability: 0.1443

## Dataset Limitation
The available customer snapshot dataset contains monthly snapshots from July 2024 to October 2025. Fresh weekly snapshots are required to demonstrate genuinely updated weekly scoring.

## Model Governance Note
The current LightGBM model has not passed the promotion criteria. Scoring was therefore executed in experimental mode.

## Technologies Used
Python, Pandas, NumPy, LightGBM, SHAP and Joblib.
