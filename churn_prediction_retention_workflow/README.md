
# Retail Customer Churn Prediction & Retention Workflow

An end-to-end machine learning project designed to identify customers at risk of churning, understand the reasons behind their behaviour, and support targeted retention campaigns through controlled experiments.

---

## 1. Problem Statement

Customers are identified as lapsed only after they stop purchasing.

Retention offers are generic.

There is no early identification of at-risk customers.

This leads to high-value customer loss and increased reacquisition costs.

### Proposed Solution

Develop a data-driven churn prediction and retention workflow that:

- Identifies customers who are likely to churn.
- Predicts churn probability using machine learning.
- Explains the top factors influencing each prediction.
- Identifies eligible high-value customers.
- Selects retention offers based on churn reasons.
- Assigns treatment and control groups.
- Measures retention uplift and campaign costs.

---

## 2. Project Objectives

1. Generate and validate retail customer transaction data.
2. Define churn using a 90-day inactivity window.
3. Engineer customer behaviour and engagement features.
4. Establish a rule-based churn prediction baseline.
5. Train and evaluate a LightGBM classification model.
6. Generate customer-level churn probabilities and explanations.
7. Build targeted retention journeys.
8. Measure campaign uplift using control groups.
9. Enforce campaign offer-cost guardrails.
10. Perform descriptive fairness analysis.

---

## 3. Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data manipulation | Pandas, NumPy |
| Machine Learning | LightGBM, Scikit-learn |
| Explainable AI | SHAP |
| Data visualization | Matplotlib, Seaborn |
| Statistical analysis | NumPy, SciPy-compatible statistical methods |
| Testing | Pytest |
| Development | Visual Studio Code |
| Version control | Git, GitHub |

---

## 4. Project Architecture

```text
churn_prediction_retention_workflow/
│
├── data/
│   ├── generated_data.py
│   ├── validate_data.py
│   ├── engagement_data.py
│   ├── validate_engagement.py
│   └── prepare_dataset.py
│
├── features/
│   ├── churn_label.py
│   ├── feature_engineering.py
│   └── snapshot_feature.py
│
├── models/
│   ├── baseline.py
│   ├── train.py
│   ├── train_lightgbm.py
│   ├── promotion.py
│   ├── explain.py
│   └── model_registry.py
│
├── scoring/
│   ├── score.py
│   └── weekly_customer_scores.csv
│
├── journeys/
│   ├── journey_assignment.py
│   ├── uplift_analysis.py
│   ├── offer_cost_guardrail.py
│   └── test files
│
├── reporting/
│   ├── fairness_audit.py
│   ├── uplift.py
│   └── fairness reports
│
├── tests/
│   ├── test_feature_acceptance.py
│   ├── test_model_acceptance.py
│   └── test_journey_acceptance.py
│
├── notebooks/
│
├── config.py
├── README.md
└── RUNBOOK.md
```

---

## 5. Churn Definition

A customer is labelled as churned when:

- The customer has made at least one purchase during the previous 365 days.
- The customer makes no purchase during the 90 days following the snapshot date.

The project uses a 90-day churn observation window.

---

## 6. Feature Engineering

The workflow uses customer purchasing behaviour and engagement information.

Important features include:

- `recency_days`
- `frequency_365d`
- `monetary_365d`
- `avg_basket_365d`
- `days_between_last_two_purchases`
- `share_discount_orders_90d`
- `categories_bought_365d`
- `email_open_rate_90d`
- `app_sessions_30d`
- `loyalty_points_balance`

All transaction-based features must respect the snapshot date to prevent future data leakage.

---

## 7. Machine Learning Approach

### Baseline Model

The baseline identifies churn risk using:

```python
recency_days > 60 and frequency_365d <= 2
```

### Advanced Model

The project uses a LightGBM gradient-boosted classification model.

The model is evaluated using chronological training, validation and test periods.

### Model Evaluation

The latest recorded evaluation:

| Metric | Result |
|---|---:|
| Test ROC-AUC | 0.7084 |
| Average Precision | 0.2781 |
| Model top-decile precision | 0.3499 |
| Baseline top-decile precision | 0.3804 |
| Required model precision | 0.4184 |
| Promotion lift | 0.9199 |
| Promotion decision | Not promoted |

**Important:** The current model did not meet the required promotion threshold of 1.10 times baseline top-decile precision. It must not be represented as production-approved.

---

## 8. Customer Scoring and Explainability

The scoring workflow generates:

- Customer ID
- Churn probability
- Scoring date
- Top three churn reasons
- Model version
- Scoring mode
- Scoring timestamp

SHAP is used to identify the most influential features behind individual predictions.

The current scoring output contains 17,672 active customers from the latest available snapshot.

The highest recorded churn probability was approximately 0.1794. No customers crossed the 0.60 journey-entry threshold in that scoring run.

---

## 9. Retention Journey Strategy

Customers qualify for retention journeys when all conditions are satisfied:

- Churn probability is at least 0.60.
- Customer value band is Gold or Platinum.
- Marketing consent is available.

### Offer Selection

| Churn reason | Retention offer |
|---|---|
| Price or discount sensitivity | Discount offer |
| Category-related interest | Category recommendation |
| Other reasons, including recency | Purchase reminder |

### Experiment Assignment

- 80% treatment group.
- 20% control group.
- Random seed: 42.
- Control customers receive no retention offer.

---

## 10. Uplift Measurement

Retention is measured by checking whether a customer purchases within 90 days after entering a retention journey.

Campaign uplift is calculated as:

```text
Uplift = Treatment Retention Rate - Control Retention Rate
```

A 95% confidence interval is calculated using the pooled two-proportion z-test.

The workflow also rejects incomplete 90-day observation windows.

---

## 11. Offer Cost Guardrail

The maximum permitted campaign offer cost is:

```text
Maximum Offer Cost = 8% × Expected Value Saved
```

Expected value saved is calculated using churn probability multiplied by the customer's 12-month spend for treated customers.

Campaigns exceeding the permitted cost limit fail the guardrail.

---

## 12. Fairness Audit

The project includes descriptive fairness analysis across:

- Gender
- Age group
- City
- Customer value band

The audit reports group sizes and selection rates.

It is descriptive analysis, not a formal fairness certification. The current scoring run produced zero journey selections at the 0.60 threshold, so selection-rate comparisons should be interpreted accordingly.

---

## 13. Acceptance Testing

The project includes automated tests for the eight acceptance scenarios defined in the TDD.

| Test | Validation |
|---|---|
| T-01 | Churn label definition |
| T-02 | Prevention of future data leakage |
| T-03 | Baseline churn rule |
| T-04 | Model promotion gate |
| T-05 | Retention journey eligibility |
| T-06 | Reproducible control-group assignment |
| T-07 | Retention uplift calculation |
| T-08 | Offer cost guardrail |

Additional tests validate fairness reporting, incomplete observation windows, invalid inputs and campaign assignment behaviour.

### Latest Test Results

```text
29 passed in 5.62s
```

---

## 14. Configuration

| Parameter | Value |
|---|---:|
| CHURN_DAYS | 90 |
| ACTIVE_DAYS | 365 |
| SCORE_THRESHOLD | 0.60 |
| CONTROL_PCT | 20% |
| GUARDRAIL_PCT | 8% |
| PROMOTION_LIFT | 1.10 |
| RANDOM_SEED | 42 |

---

## 15. Important Project Limitations

1. The transaction and engagement datasets are synthetic.
2. The observed synthetic churn rate was approximately 11.12%, below the TDD's target range of 15–25%.
3. Engagement data is generated as static aggregate data rather than historically snapshot-specific events.
4. Customer IDs can appear across chronological dataset splits; this is not an independent customer-level holdout.
5. The current model failed the promotion gate.
6. The latest scoring run produced no customers above the 0.60 journey-entry threshold.
7. Weekly scoring is supported as a repeatable workflow, but automated scheduling has not been demonstrated.
8. Synthetic demographic and consent fields should not be treated as real customer information.

---

## 16. Future Enhancements

- Improve model performance and calibration.
- Investigate stronger feature engineering and hyperparameter optimization.
- Introduce customer-level holdout validation.
- Implement historical engagement event generation.
- Integrate a production feature store.
- Automate weekly scoring and monitoring.
- Integrate retention journeys with marketing platforms.
- Expand campaign experimentation and monitoring.
- Introduce formal fairness evaluation criteria.

---

## 17. Final Project Status

**Automated test suite:** 29 tests passed.

**Model promotion:** Not approved.

**Journey logic:** Acceptance tests passed.

**Uplift calculation:** Acceptance test passed.

**Offer cost guardrail:** Acceptance tests passed.

**Fairness analysis:** Implemented as descriptive reporting.

This project demonstrates an end-to-end retail churn prediction and retention workflow, from synthetic data generation and feature engineering to machine learning, explainability, retention experimentation and business impact measurement.
