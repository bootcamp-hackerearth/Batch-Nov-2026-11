# Day 5 – Journey Assignment Data Model

## Project
Churn Prediction & Retention Workflow (RET-CP-05)

## Objective
To model the journey_assignment table as a Python class using dataclasses.

## Tasks Completed

### 1. Created JourneyAssignment Model
Created `journey_assignment.py` inside the `journeys` folder.

Implemented the `JourneyAssignment` class with the following fields:

- campaign_id
- customer_id
- group
- offer_code
- entered_at
- retained_90d

### 2. Data Types
- `str` for campaign ID, customer ID, group and offer code.
- `date` for the journey entry date.
- `Optional[bool]` for the retention outcome.
- `Optional[str]` for the offer code, allowing None for control customers.

### 3. Testing
Tested the class using two sample customers.

**Treatment customer:**
- Customer ID: C001
- Group: treatment
- Offer code: DISC10
- Retention outcome: None

**Control customer:**
- Customer ID: C002
- Group: control
- Offer code: None
- Retention outcome: None

Both test cases executed successfully without errors.

## Expected Outcome
The JourneyAssignment class was created and tested successfully. It can represent both treatment and control group assignments.

## Status
Completed.