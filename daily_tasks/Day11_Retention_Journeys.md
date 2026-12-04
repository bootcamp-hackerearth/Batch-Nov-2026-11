# Day 11 – Retention Journey Assignment

## Objective
Implement customer eligibility and treatment/control group assignment for the retention workflow.

## Tasks Completed

### 1. Customer Eligibility
- Identified customers with churn probability greater than or equal to 0.60.
- Selected only Gold and Platinum customer value segments.
- Excluded customers without marketing consent.

### 2. Retention Offer Selection
- Implemented discount offers for price-related churn reasons.
- Implemented category recommendations for category-related reasons.
- Implemented purchase reminders for other churn reasons.

### 3. Treatment and Control Groups
- Assigned 20% of eligible customers to the control group.
- Assigned 80% to the treatment group.
- Ensured control customers do not receive offers.
- Used a fixed random seed of 42 for reproducibility.

### 4. Validation Results

Tested using 100 controlled sample customers.

| Validation | Result |
|---|---:|
| Eligible customers | 100 |
| Control group | 20 |
| Treatment group | 80 |
| Control customers receiving offers | 0 |
| Treatment customers receiving offers | 80 |
| Reproducibility | Passed |

### 5. Real Dataset Result
- Total scored customers: 17,672.
- Eligible journey customers: 0.
- No customers currently met all eligibility conditions because the model's churn probabilities were below the required 0.60 threshold.

## Technologies Used
Python, Pandas and NumPy.

## Outcome
Implemented and validated customer eligibility, retention offer selection, reproducible random assignment and treatment/control group separation.