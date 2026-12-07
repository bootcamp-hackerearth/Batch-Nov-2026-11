"""Safe UTF-8 JSON and CSV file I/O utilities for RET-CP-05 (S1-T33)."""

import csv
from dataclasses import asdict, is_dataclass
import json
from pathlib import Path
from typing import Any


def save_json_report(data: Any, file_path: str | Path) -> Path:
    """Save a JSON-serializable report or metadata payload with UTF-8 encoding."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, mode="w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
    return path


def load_json_report(file_path: str | Path) -> Any:
    """Load a JSON report from disk, raising FileNotFoundError with a clear message if missing."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"JSON report file not found: {path}")
    with open(path, mode="r", encoding="utf-8") as fh:
        return json.load(fh)


def _to_row_dict(record: Any) -> dict[str, Any]:
    """Convert a dict or dataclass instance into a plain dictionary."""
    if isinstance(record, dict):
        return record
    if is_dataclass(record) and not isinstance(record, type):
        return asdict(record)
    raise TypeError(f"Unsupported record type for CSV export: {type(record).__name__}")


def export_assignments_csv(records: list[Any], file_path: str | Path) -> Path:
    """Export journey assignment dicts or dataclasses to a UTF-8 CSV file."""
    if not records:
        raise ValueError("Cannot export empty records list to CSV.")

    rows = [_to_row_dict(rec) for rec in records]
    fieldnames = list(rows[0].keys())
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, mode="w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return path
