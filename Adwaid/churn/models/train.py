from datetime import datetime


def _shift_months(date_str: str, months: int) -> str:
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    total_months = (dt.year * 12 + dt.month - 1) + months
    year, month_idx = divmod(total_months, 12)
    month = month_idx + 1
    max_day = [31, 29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28,
               31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
    return datetime(year, month, min(dt.day, max_day)).strftime("%Y-%m-%d")


def compute_pos_weight(rows: list[dict], target_key: str = "label_churn") -> float:
    neg_count = sum(1 for r in rows if r[target_key] == 0)
    pos_count = sum(1 for r in rows if r[target_key] == 1)
    return neg_count / pos_count if pos_count else 1.0


def should_promote_model(precision_top_decile: float, baseline_precision: float) -> bool:
    return precision_top_decile >= 1.10 * baseline_precision


def time_split_training(
    snapshots: list[dict],
    train_end: str,
    valid_months: int = 1,
    test_months: int = 1,
    date_key: str = "snapshot_date",
) -> dict[str, list[dict]]:
    train_cutoff = _shift_months(train_end, -(valid_months + test_months))
    test_start = _shift_months(train_end, -test_months)

    train_rows = [dict(r) for r in snapshots if r[date_key] <= train_cutoff]
    valid_rows = [dict(r) for r in snapshots if train_cutoff < r[date_key] <= test_start]
    test_rows = [dict(r) for r in snapshots if test_start < r[date_key] <= train_end]

    return {
        "train": train_rows,
        "valid": valid_rows,
        "test": test_rows,
    }


if __name__ == "__main__":
    sample_snapshots = [
        {"customer_id": "C001", "snapshot_date": "2026-08-15", "label_churn": 0},
        {"customer_id": "C002", "snapshot_date": "2026-09-15", "label_churn": 1},
        {"customer_id": "C003", "snapshot_date": "2026-10-15", "label_churn": 0},
        {"customer_id": "C004", "snapshot_date": "2026-11-15", "label_churn": 1},
    ]
    splits = time_split_training(sample_snapshots, train_end="2026-11-30", valid_months=1, test_months=1)
    print(splits)
    print("pos_weight:", compute_pos_weight(splits["train"]))
    print("promote:", should_promote_model(0.45, 0.35))