# Day 33 – Build Dashboard with Bootstrap Cards

## Objective
Build a dashboard using Bootstrap cards to display key counts and status information from the `snapshot_feature`, `score`, `journey_assignment`, and `model_registry` database tables.

## Implementation
- Created a dashboard metrics API endpoint: `/api/v1/dashboard/metrics`.
- Used SQLAlchemy to retrieve record counts from the four database tables.
- Retrieved treatment and control group counts from journey assignments.
- Retrieved 90-day retention measurement information.
- Retrieved registered model count and latest model performance details.
- Created `dashboard.html` with Bootstrap cards.
- Updated the Flask dashboard route to render the new dashboard template.
- Updated `static/js/app.js` to fetch dashboard metrics using JavaScript Fetch API.
- Displayed database information dynamically on the dashboard.

## Dashboard Output

| Metric | Result |
|---|---:|
| Snapshot Features | 1 |
| Customer Scores | 1 |
| Journey Assignments | 7,613 |
| Registered Models | 4 |
| Treatment Group | 6,089 |
| Control Group | 1,524 |
| 90-Day Retention | 0 |
| Measured Retention Records | 0 |
| Latest Model AUC | 0.5992 |
| Latest Model Precision | 0.1903 |
| Model Status | Registered |

## Testing
- Started the Flask application successfully.
- Tested the dashboard metrics API using PowerShell.
- Verified that the API returned HTTP 200 with the expected database metrics.
- Opened the dashboard at `http://127.0.0.1:5000/dashboard`.
- Verified that all six Bootstrap cards displayed the retrieved database information correctly.

## Result
Successfully built and tested a dynamic Bootstrap dashboard displaying key database counts, journey assignment status, and the latest registered model performance.