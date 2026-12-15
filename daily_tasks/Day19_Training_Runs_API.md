# Day 19 – Training Runs API

## Project Focus

Implemented the Training Runs API endpoint to initiate a new machine learning model training run using a time-based data split.

## Tasks Completed

- Implemented `POST /api/v1/training-runs`.
- Integrated the model training service.
- Added support for `train_end`, `valid_months` and `test_months` parameters.
- Added request body and parameter validation.
- Implemented background model training using ThreadPoolExecutor.
- Added thread locking to prevent multiple simultaneous training runs.
- Implemented HTTP 409 Conflict when another training run is already in progress.
- Returned HTTP 202 Accepted with a generated run ID when training starts successfully.
- Added a concurrency test using pytest.

## API Request

**Endpoint:** `POST /api/v1/training-runs`

```json
{
    "train_end": "2025-06-01",
    "valid_months": 2,
    "test_months": 2
}
```

## Expected Responses

**202 – Accepted**

Returns the generated training run ID when a training job starts successfully.

**409 – Conflict**

Returned when another training run is already in progress.

**400 – Bad Request**

Returned when the request body or training parameters are invalid.

## Testing

Executed the following command:

```powershell
python -m pytest test_training_lock.py -v -s
```

### Test Results

```text
First request: 202
Second request: 409
409 Conflict test PASSED

1 passed
```

## Outcome

Successfully implemented and tested the Training Runs API, including background training execution and concurrency protection.