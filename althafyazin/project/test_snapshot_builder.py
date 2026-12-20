
from churn.data.mysql_loader import load_source_data
from churn.data.snapshot_builder import (
    generate_snapshot_dates,
    build_snapshot_dataset
)


print("\n========== SNAPSHOT DATE TEST ==========")

snapshot_dates = generate_snapshot_dates()

print("Number of snapshots:", len(snapshot_dates))
print("First snapshot:", snapshot_dates[0].date())
print("Last snapshot:", snapshot_dates[-1].date())


print("\n========== BUILDING DATASET ==========")

data = load_source_data()

dataset = build_snapshot_dataset(data)


print("\n========== DATASET SUMMARY ==========")

print("Dataset shape:", dataset.shape)

print("\nFirst five rows:")
print(dataset.head())

print("\nLast five rows:")
print(dataset.tail())

print("\nSnapshot distribution:")
print(
    dataset.groupby("snapshot_date").size()
)

print("\nChurn label distribution:")
print(
    dataset["label_churn"].value_counts()
)

print("\nChurn percentage:")
print(
    dataset["label_churn"].value_counts(normalize=True) * 100
)

print("\nMissing values:")
print(dataset.isnull().sum())

print("\n========== SNAPSHOT BUILD COMPLETE ==========")
