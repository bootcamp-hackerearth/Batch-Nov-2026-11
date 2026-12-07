"""Guided lab: Safe JSON and CSV file I/O with context managers and FileNotFoundError (S1-T32)."""

import csv
import json
from pathlib import Path
import tempfile


def write_and_read_json(records: list[dict], file_path: Path) -> list[dict]:
    """Write records to JSON and read them back using UTF-8 context managers."""
    with open(file_path, mode="w", encoding="utf-8") as fh:
        json.dump(records, fh, indent=2)

    with open(file_path, mode="r", encoding="utf-8") as fh:
        return json.load(fh)


def write_and_read_csv(records: list[dict], file_path: Path) -> list[dict]:
    """Write records to CSV and read them back using csv.DictWriter / csv.DictReader."""
    fieldnames = list(records[0].keys())
    with open(file_path, mode="w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    with open(file_path, mode="r", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def safe_read_text(file_path: Path) -> str | None:
    """Read a text file or return None if FileNotFoundError is raised."""
    try:
        with open(file_path, mode="r", encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        return None


if __name__ == "__main__":
    sample_customers = [
        {"customer_id": "CUST-01", "tier": "Gold", "score": 0.78},
        {"customer_id": "CUST-02", "tier": "Platinum", "score": 0.91},
    ]

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp = Path(tmp_dir)
        json_loaded = write_and_read_json(sample_customers, tmp / "customers.json")
        csv_loaded = write_and_read_csv(sample_customers, tmp / "customers.csv")
        missing = safe_read_text(tmp / "does_not_exist.txt")

        assert json_loaded == sample_customers
        assert len(csv_loaded) == 2
        assert csv_loaded[0]["customer_id"] == "CUST-01"
        assert csv_loaded[1]["tier"] == "Platinum"
        assert missing is None

    print("All safe file I/O checks passed!")
