# Day 7 – Uplift with Confidence Interval

## 1. Objective
Implement a Python function to calculate retention uplift and its 95% confidence interval using a two-proportion z-test.

## 2. Implementation
Created `uplift.py` inside the reporting folder.

Implemented the `calculate_uplift()` function to calculate:
- Treatment retention rate
- Control retention rate
- Retention uplift
- Pooled retention rate
- Standard error
- Z-test statistic
- 95% confidence interval

## 3. Testing
Tested the function using the T-07 example from the project specification.

**Input:**
- Treatment: 180 retained out of 1,000 customers.
- Control: 150 retained out of 1,000 customers.

**Results:**
- Treatment retention: 18%
- Control retention: 15%
- Uplift: 3 percentage points
- Pooled retention rate: 16.5%
- Standard error: 0.01660
- Z-statistic: 1.8073
- 95% confidence interval: -0.00254 to 0.06254

## 4. Interpretation
The treatment group showed a 3-percentage-point higher retention rate than the control group.

However, the confidence interval includes zero. Therefore, the observed uplift is not statistically significant at the 5% significance level.

## 5. Outcome
Successfully implemented and tested the uplift calculation function using the project's T-07 example.