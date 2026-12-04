# Day 12 – Uplift Analysis

## Objective
Implement customer retention measurement and uplift analysis according to F-08 of the project TDD.

## Tasks Completed

### 1. 90-Day Retention Measurement
- Identified customers who made at least one purchase within 90 days after journey entry.
- Distinguished treatment and control customers.
- Excluded incomplete observation windows.

### 2. Uplift Calculation
- Calculated treatment retention rate.
- Calculated control retention rate.
- Calculated uplift as treatment retention rate minus control retention rate.

### 3. Statistical Analysis
- Implemented pooled two-proportion z-test.
- Calculated standard error.
- Calculated the 95% confidence interval using a z-value of 1.96.

### 4. Validation Results

| Test | Result |
|---|---|
| T-07 uplift calculation | Passed |
| 90-day retention measurement | Passed |
| Incomplete observation window | Passed |
| Missing retention outcomes | Passed |

### 5. T-07 Acceptance Test

| Metric | Result |
|---|---:|
| Treatment retention | 18% |
| Control retention | 15% |
| Uplift | 3% |
| Standard error | 0.0166 |
| 95% confidence interval | -0.0025 to 0.0625 |

### Technologies Used
Python, Pandas and NumPy.

## Outcome
Implemented and validated 90-day retention measurement, treatment-control uplift calculation, confidence intervals and observation-window validation.

Note: T-07 was validated using synthetic test data. Actual campaign uplift has not yet been measured.