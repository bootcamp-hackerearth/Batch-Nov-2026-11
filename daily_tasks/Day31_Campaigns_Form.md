
# Day 31 – Build the Campaigns Form Page

## Objective
Build a Campaigns form page using HTML5 validation and submit campaign details to the Flask backend using JavaScript fetch().

## Implementation

### 1. Campaigns HTML Page
- Created `campaigns.html` inside the templates folder.
- Designed a Create Campaign form using Bootstrap 5.
- Added the following input fields:
  - Campaign ID
  - Entered At
  - Control Percentage
  - Minimum Probability
  - Eligible Customer Value Bands (Gold and Platinum)
  - Random Seed

### 2. HTML5 Form Validation
Implemented HTML5 validation attributes:
- `required` for mandatory fields.
- `min="10"` and `max="50"` for Control Percentage.
- `min="0"` and `max="1"` for Minimum Probability.
- `step="1"` for integer inputs.
- Added validation to ensure at least one customer value band is selected.

### 3. Flask Integration
- Added the `/campaigns` GET route in `api/app.py`.
- Configured the page to render `campaigns.html`.
- Used the existing POST endpoint `/api/v1/campaigns` to create campaigns.

### 4. JavaScript Functionality
Updated `static/js/app.js` to:
- Handle Campaigns form submission.
- Validate the form before submission.
- Collect the selected customer value bands.
- Convert numeric fields into numbers.
- Send campaign data using the Fetch API with a POST request.
- Display success and error messages.
- Disable the submit button while processing the request.

### 5. Navigation
- Added the Campaigns link to `templates/base.html`.
- Made the Campaigns page accessible through the main navigation bar.

## Testing and Output

### HTML5 Validation
- Tested empty Campaign ID validation.
- Tested Control Percentage with an invalid value of 5.
- Browser correctly prevented invalid form submission.

### API Testing
- Tested duplicate Campaign ID and received HTTP 409 Conflict.
- Changed the Campaign ID to a unique value.
- Successfully created the campaign with HTTP 201 Created.

### Successful Output
- Campaign ID: CAMPAIGN_002
- Eligible Customers: 0
- Treatment Group: 0
- Control Group: 0

The API successfully created the campaign. No customers matched the eligibility criteria for the submitted campaign settings.

## Files Created
- `churn_prediction_retention_workflow/templates/campaigns.html`
- `daily_tasks/Day31_Campaigns_Form.md`

## Files Modified
- `churn_prediction_retention_workflow/api/app.py`
- `churn_prediction_retention_workflow/static/js/app.js`
- `churn_prediction_retention_workflow/templates/base.html`

## Final Status
Successfully completed the Day 31 Campaigns Form Page with HTML5 validation, JavaScript Fetch API integration, and Flask backend connectivity. Verified successful campaign creation with HTTP 201 response.
