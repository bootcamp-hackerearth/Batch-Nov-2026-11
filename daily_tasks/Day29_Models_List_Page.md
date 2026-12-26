# Sprint 3 – Day 29: Build Models List Page

## Objective
Build a Models List Page using a Bootstrap table and JavaScript Fetch API to retrieve the latest customer churn prediction model metrics from the backend.

## Implementation

### 1. Flask Backend Route
- Added the `/models` GET route in `api/app.py`.
- Rendered the `models.html` template.
- Used the existing API endpoint to retrieve the latest model metrics.

### 2. Models HTML Page
- Created `templates/models.html`.
- Added the Model Performance heading.
- Created a responsive Bootstrap table.
- Added Metric and Value columns.
- Added `modelsTableBody` to display dynamically loaded metrics.
- Added `modelsMessage` to display loading, success and error messages.

### 3. JavaScript Fetch API
- Updated `static/js/app.js`.
- Preserved the existing Training Form JavaScript functionality.
- Added Models page functionality using JavaScript `fetch()`.
- Retrieved data from:

`GET /api/v1/models/latest/metrics`

- Dynamically populated the Bootstrap table using the returned JSON response.
- Implemented error handling and success messages.

### 4. Navigation
- Updated the Models navigation link in `templates/base.html`.
- Connected the navigation link to `/models`.

## API Response

Successfully retrieved the following model metrics:

```json
{
    "auc_test": 0.5992,
    "baseline_precision_top_decile": 0.3384,
    "precision_top_decile": 0.1903
}
```

## Output

| Metric | Value |
|---|---:|
| AUC Test | 0.5992 |
| Baseline Precision (Top Decile) | 0.3384 |
| Model Precision (Top Decile) | 0.1903 |

## Testing and Verification

- Verified the backend metrics API using PowerShell `Invoke-RestMethod`.
- Verified the `/models` route returned HTTP 200 OK.
- Opened the Models page in the browser.
- Confirmed that all three model metrics were dynamically displayed.
- Verified the success message: "Model metrics loaded successfully."
- Confirmed that the existing Training Form JavaScript functionality was preserved.

## GitHub

- Branch: `barath-kumar-3`
- Implementation commit: `4673872`
- Commit message: `Complete Day 29 - Build Models List Page`

## Final Status

Successfully completed the Day 29 Models List Page using Flask, Bootstrap 5, JavaScript Fetch API and the existing backend metrics endpoint.

The implementation was tested successfully and pushed to the GitHub branch `barath-kumar-3`.