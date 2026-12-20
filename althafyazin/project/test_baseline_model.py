
import math
import pandas as pd

from churn.data.mysql_loader import load_source_data
from churn.data.snapshot_builder import build_snapshot_dataset
from churn.models.train import time_split
from churn.models.baseline import predict_baseline


# 1. Generate dataset
data = load_source_data()
df = build_snapshot_dataset(data)

# 2. Get test dataset
train, valid, test = time_split(
    df,
    train_end=df["snapshot_date"].max(),
    train_months=12,
    valid_months=2,
    test_months=2
)

# 3. Apply baseline rule
test = test.copy()

test["baseline_prediction"] = test.apply(
    lambda row: int(
        predict_baseline(
            row["recency_days"],
            row["frequency_365d"]
        )
    ),
    axis=1
)

y_true = test["label_churn"]
y_pred = test["baseline_prediction"]

# 4. Calculate classification metrics
tp = ((y_true == 1) & (y_pred == 1)).sum()
tn = ((y_true == 0) & (y_pred == 0)).sum()
fp = ((y_true == 0) & (y_pred == 1)).sum()
fn = ((y_true == 1) & (y_pred == 0)).sum()

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0

f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall else 0
)

accuracy = (tp + tn) / len(test)

print("\n========== BASELINE MODEL RESULTS ==========")

print("Test records:", len(test))
print("Actual churners:", int(y_true.sum()))
print("Predicted churners:", int(y_pred.sum()))

print("\nConfusion matrix:")
print("True positives:", tp)
print("True negatives:", tn)
print("False positives:", fp)
print("False negatives:", fn)

print("\nClassification metrics:")
print(f"Accuracy:  {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall:    {recall:.4f}")
print(f"F1-score:  {f1:.4f}")

# 5. Baseline top-decile precision
# Rank rule-positive customers first.
# Break ties using recency and purchase frequency.
ranked = test.sort_values(
    by=[
        "baseline_prediction",
        "recency_days",
        "frequency_365d"
    ],
    ascending=[False, False, True]
)

top_decile_count = math.ceil(len(ranked) * 0.10)
top_decile = ranked.head(top_decile_count)

baseline_top_decile_precision = (
    top_decile["label_churn"].sum() / top_decile_count
)

print("\nTop-decile evaluation:")
print("Top-decile customers:", top_decile_count)

print(
    "Baseline top-decile precision:",
    round(baseline_top_decile_precision, 4)
)

print("\n========== BASELINE EVALUATION COMPLETE ==========")
