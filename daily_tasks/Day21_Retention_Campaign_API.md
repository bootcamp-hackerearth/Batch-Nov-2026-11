# Day 21 – Retention Campaign API

## Task
Implemented the POST `/api/v1/campaigns` endpoint to create a retention campaign.

## Features Implemented
- Accepts campaign ID.
- Supports configurable minimum churn probability.
- Supports customer value bands.
- Supports configurable control group percentage.
- Supports random seed for reproducible assignments.
- Assigns eligible customers to treatment and control groups.
- Returns campaign creation results.

## Validation
- Returns HTTP 422 when `control_pct` is below 10.
- Returns HTTP 422 when `control_pct` is above 50.
- Accepts valid control percentages from 10 to 50.

## API Response
Successful requests return HTTP 201 with:
- campaign_id
- eligible
- treatment
- control

## Testing Results
- Invalid lower boundary (5): Passed.
- Invalid upper boundary (60): Passed.
- Valid control percentage (10): Passed.
- Valid control percentage (20): Passed.
- Valid control percentage (50): Passed.
- Complete project test suite: 18 passed.

## Status
Completed successfully.