# Day 6 – Model Registry and Time-Split Training

## 1. Objective
Create a Model Registry data model and implement a time-based dataset splitting function for the churn prediction workflow.

## 2. Model Registry
Created `model_registry.py` using Python dataclasses.

The class stores:
- `model_version`: Version of the trained model.
- `trained_at`: Date and time when the model was trained.
- `auc_test`: Test dataset AUC score.
- `precision_top_decile`: Precision among the highest-risk 10% of customers.
- `features`: Features used by the model.
- `file_path`: Location of the saved model.

## 3. Time-Split Training
Created `train.py` with a function called `time_split_data()`.

The function divides customer snapshots into three datasets:
- Training dataset
- Validation dataset
- Testing dataset

It uses snapshot dates to maintain the correct chronological order and avoids randomly mixing future data into earlier training periods.

## 4. Testing
Tested the function using six sample snapshot dates.

**Test results:**
- Training: July 31 and August 31, 2026.
- Validation: September 30 and October 31, 2026.
- Testing: November 30 and December 31, 2026.

The function successfully returned all three datasets.

## 5. Outcome
Successfully created and tested the Model Registry class and the initial time-split data preparation function.