# Churn Prediction & Retention Workflows

## Project Overview

This project identifies customers who are likely to stop purchasing from a retail business and helps the business plan retention activities.

It analyzes customer purchase behaviour, calculates churn risk, identifies eligible customers, assigns treatment and control groups, evaluates retention uplift, and checks offer costs.

## Technologies Used

- Python 3
- Pandas
- Scikit-learn
- LightGBM (planned model component)
- Pytest

## Project Workflow

1. Load customer data.
2. Prepare customer features.
3. Identify churn labels.
4. Predict customer risk using baseline rules.
5. Calculate churn risk scores.
6. Generate reasons for customer risk.
7. Check retention journey eligibility.
8. Assign treatment and control groups.
9. Calculate retention uplift.
10. Check offer cost guardrails.
11. Generate reports and save results.

## Project Structure

```text
churn_prediction/
│
├── data/
│   ├── customer_data.csv
│   ├── generate_data.py
│   └── scored_customers.csv
│
├── features/
│   ├── features.py
│   └── label.py
│
├── models/
│   └── baseline.py
│
├── scoring/
│   ├── score.py
│   └── reasons.py
│
├── journeys/
│   ├── eligibility.py
│   └── assign.py
│
├── reporting/
│   ├── uplift.py
│   └── guardrail.py
│
├── tests/
│
└── main.py
```

## Configuration

The project uses the following business rules:

- Churn period: 90 days
- Active customer period: 365 days
- Churn risk threshold: 0.60
- Control group percentage: 20%
- Offer cost guardrail: 8%
- Model promotion improvement: 10%

## How to Run

### 1. Install dependencies

```bash
pip install pandas numpy pytest scikit-learn lightgbm
```

### 2. Generate customer data

```bash
python data/generate_data.py
```

### 3. Run the application

```bash
python main.py
```

### 4. Run unit tests

```bash
python -m pytest -v
```

## Application Menu

The application provides the following options:

1. Run Complete Churn Workflow
2. View Customer Summary
3. View Risk Analysis
4. View Retention Report
5. View Offer Guardrail Report
6. Exit

## Testing

The project includes unit tests for feature preparation, churn labelling, baseline prediction, risk scoring, journey eligibility, model promotion, uplift reporting, and offer guardrails.

Current test result: **40 tests passed.**

## Demo Data Note

The project uses synthetic customer data for demonstration.

Retention outcomes are simulated using available customer recency information. In a real-world implementation, actual post-campaign purchase records would be used to measure customer retention and campaign uplift.

## Expected Output

- Customer churn risk scores
- Customer risk reasons
- Treatment and control group assignments
- Retention uplift report with a 95% confidence interval
- Offer cost approval and rejection report
- Scored customer CSV file

## Conclusion

This project demonstrates how customer analytics and business rules can support churn identification and customer retention decisions in the retail domain.