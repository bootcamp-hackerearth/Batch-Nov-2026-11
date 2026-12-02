def time_split_training(
    records: list[dict],
    date_key: str = "snapshot_date",
    train_ratio: float = 0.8,
) -> tuple[list[dict], list[dict]]:
    # Sort records chronologically without mutating caller list
    ordered = sorted(records, key=lambda row: row[date_key])
    split_idx = int(len(ordered) * train_ratio)

    # Return train and test splits as new lists
    train_data = list(ordered[:split_idx])
    test_data = list(ordered[split_idx:])
    return train_data, test_data


if __name__ == "__main__":
    sample_rows = [
        {"customer_id": "C001", "snapshot_date": "2026-10-01", "label_churn": 0},
        {"customer_id": "C002", "snapshot_date": "2026-10-15", "label_churn": 1},
        {"customer_id": "C003", "snapshot_date": "2026-11-01", "label_churn": 0},
        {"customer_id": "C004", "snapshot_date": "2026-11-15", "label_churn": 1},
        {"customer_id": "C005", "snapshot_date": "2026-12-01", "label_churn": 0},
    ]
    train_set, test_set = time_split_training(sample_rows, train_ratio=0.6)
    print("Train:", train_set)
    print("Test:", test_set)