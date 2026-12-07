"""Unit tests for Day 11: RET-CP-05 custom exceptions and safe file I/O utilities."""

import csv
from pathlib import Path

import pytest

from churn.exceptions import (
    ChurnDefinitionError,
    ChurnRuleError,
    DataLeakageError,
    GuardrailExceededError,
    ModelPromotionError,
)
from churn.io_utils import export_assignments_csv, load_json_report, save_json_report
from churn.journeys.journey_assignment import JourneyAssignment
from practice_day11.custom_exceptions_lab import (
    InsufficientBalanceError,
    InvalidAmountError,
    process_payment,
)


def test_ret_cp_05_custom_exceptions() -> None:
    assert issubclass(ChurnDefinitionError, ChurnRuleError)
    assert issubclass(DataLeakageError, ChurnRuleError)
    assert issubclass(ModelPromotionError, ChurnRuleError)
    assert issubclass(GuardrailExceededError, ChurnRuleError)

    with pytest.raises(DataLeakageError, match="snapshot"):
        raise DataLeakageError("Event date 2026-12-01 > snapshot date 2026-11-30")

    with pytest.raises(ModelPromotionError, match="10%"):
        raise ModelPromotionError("Lift 0.04 is below 10% threshold")

    with pytest.raises(GuardrailExceededError, match="8%"):
        raise GuardrailExceededError("Offer cost 9.2% exceeds 8% cap")

    with pytest.raises(ChurnRuleError):
        raise ChurnDefinitionError("Invalid churn window")


def test_io_utils_json_and_csv_roundtrip(tmp_path: Path) -> None:
    report = {"model_version": "lgbm-v1", "auc_test": 0.86, "passed_r03": True}
    json_path = tmp_path / "nested" / "model_report.json"

    saved_path = save_json_report(report, json_path)
    assert saved_path.exists()
    assert load_json_report(json_path) == report

    assignments = [
        JourneyAssignment("camp-01", "cust-01", "treatment", "SAVE20", "2026-09-01", True),
        JourneyAssignment("camp-01", "cust-02", "control", None, "2026-09-01", False),
    ]
    csv_path = tmp_path / "exports" / "assignments.csv"
    export_assignments_csv(assignments, csv_path)

    with open(csv_path, mode="r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))

    assert len(rows) == 2
    assert rows[0]["customer_id"] == "CUST-01"
    assert rows[0]["offer_code"] == "SAVE20"
    assert rows[1]["group"] == "control"


def test_io_utils_missing_file_and_empty_csv(tmp_path: Path) -> None:
    missing = tmp_path / "missing.json"
    with pytest.raises(FileNotFoundError, match="JSON report file not found"):
        load_json_report(missing)

    with pytest.raises(ValueError, match="empty"):
        export_assignments_csv([], tmp_path / "empty.csv")


def test_practice_day11_process_payment() -> None:
    assert process_payment(100.0, 25.0) == 75.0
    with pytest.raises(InvalidAmountError):
        process_payment(100.0, 0.0)
    with pytest.raises(InsufficientBalanceError):
        process_payment(20.0, 50.0)
