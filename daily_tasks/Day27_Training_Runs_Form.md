# Day 27 – Training Runs Form

## Objective
Build a training-runs form page using HTML5 validation attributes and JavaScript Fetch API to submit training requests to the Flask backend.

## Implementation

### 1. Training Form Page
- Created `templates/training.html`.
- Extended the existing `base.html` layout.
- Added a Training Configuration section.
- Added the following form fields:
  - Training End Date
  - Validation Months
  - Test Months
- Added HTML5 validation using `required`, `min`, and `step` attributes.
- Set default values of 2 for validation and test months.

### 2. Flask Integration
- Added the `/training` GET route in `api/app.py`.
- Updated the navigation bar in `base.html` to link to the training page.

### 3. JavaScript Integration
- Updated `static/js/app.js`.
- Added form submission handling using JavaScript.
- Implemented HTML5 form validation using `checkValidity()` and `reportValidity()`.
- Used the Fetch API to send a POST request to `/api/v1/training-runs`.
- Sent the form values as a JSON payload.
- Added success and error message handling.
- Disabled the submit button while a request is being processed.

## Testing and Verification

| Test | Result |
|---|---|
| Training page loads successfully | Passed – HTTP 200 |
| HTML5 required-field validation | Passed |
| JavaScript file loads successfully | Passed |
| Invalid training date | Passed – HTTP 400 |
| Zero validation months | Passed – HTTP 400 |

## Files Created
- `templates/training.html`
- `daily_tasks/Day27_Training_Runs_Form.md`

## Files Modified
- `api/app.py`
- `templates/base.html`
- `static/js/app.js`

## Outcome
Successfully implemented the training-runs form page with HTML5 validation and JavaScript Fetch API integration. Verified the page, frontend validation, JavaScript loading, and backend rejection of invalid inputs.

A successful training submission was not triggered during testing to avoid starting an actual model training run.