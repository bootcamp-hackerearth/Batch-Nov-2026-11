
# Day 22 – Campaign Uplift Report API

## Implementation
- Implemented GET /api/v1/campaigns/{campaign_id}/uplift.
- Retrieves campaign treatment and control assignments.
- Measures customer retention over 90 days.
- Calculates treatment retention rate, control retention rate, uplift, and 95% confidence interval.
- Calculates expected value saved using churn probability and customer 12-month spend.
- Returns HTTP 404 for an unknown campaign.
- Returns HTTP 422 when uplift calculation encounters invalid or incomplete data.

## Acceptance Tests
- T-01: Churn label rule – PASSED.
- T-02: Future transaction leakage prevention – PASSED.
- Unknown campaign – HTTP 404 – PASSED.

## Test Results
- Total tests: 19
- Passed: 19
- Failed: 0
