
from churn.data.mysql_loader import load_source_data
from churn.data.snapshot_builder import build_snapshot_dataset

from churn.models.train import (
    time_split,
    prepare_datasets,
    calculate_positive_class_weight
)


# Generate dataset
data = load_source_data()
df = build_snapshot_dataset(data)

train_end = df["snapshot_date"].max()

print("\n========== TIME SPLIT ==========")

train, valid, test = time_split(
    df,
    train_end=train_end
)

print("Training period:")
print(train["snapshot_date"].min(), "to",
      train["snapshot_date"].max())

print("Validation period:")
print(valid["snapshot_date"].min(), "to",
      valid["snapshot_date"].max())

print("Testing period:")
print(test["snapshot_date"].min(), "to",
      test["snapshot_date"].max())

print("\nSnapshot counts:")
print("Train:", train["snapshot_date"].nunique())
print("Validation:", valid["snapshot_date"].nunique())
print("Test:", test["snapshot_date"].nunique())


print("\n========== PREPROCESSING ==========")

(
    X_train, X_valid, X_test,
    y_train, y_valid, y_test
) = prepare_datasets(df, train_end)


print("Training features:", X_train.shape)
print("Validation features:", X_valid.shape)
print("Testing features:", X_test.shape)

print("\nTarget distributions:")
print("Train:\n", y_train.value_counts())
print("Validation:\n", y_valid.value_counts())
print("Test:\n", y_test.value_counts())

print("\nMissing values after preprocessing:")
print("Train:", X_train.isnull().sum().sum())
print("Validation:", X_valid.isnull().sum().sum())
print("Test:", X_test.isnull().sum().sum())

print(
    "\nPositive class weight:",
    calculate_positive_class_weight(y_train)
)

print("\nFeatures used:")
print(X_train.columns.tolist())

print("\nPreprocessing completed successfully.")
