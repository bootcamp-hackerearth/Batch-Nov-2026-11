"""Unit and subprocess tests for Day 15 CLI (churn/cli.py and practice_day15/mini_cli.py)."""

import subprocess
import sys

from churn.cli import main as churn_cli_main
from practice_day15.mini_cli import main as mini_cli_main


def test_churn_cli_valid_subprocess() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "churn.cli"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    for stage in ("[T-01]", "[T-02]", "[T-03]", "[T-04]", "[T-05]", "[T-06]", "[T-07]", "[T-08]"):
        assert stage in proc.stdout


def test_churn_cli_invalid_subprocess() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "churn.cli", "--invalid"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 1
    assert "[VALIDATION ERROR]" in proc.stderr
    assert "Traceback" not in proc.stderr


def test_churn_cli_bad_date_returns_1(capsys) -> None:
    code = churn_cli_main(["--snapshot-date", "not-a-date"])
    captured = capsys.readouterr()
    assert code == 1
    assert "[VALIDATION ERROR]" in captured.err


def test_practice_day15_mini_cli(capsys) -> None:
    assert mini_cli_main(["--customer", "cust-77", "--spend", "99.5"]) == 0
    out = capsys.readouterr().out
    assert "CUST-77" in out

    assert mini_cli_main(["--invalid"]) == 1
    err = capsys.readouterr().err
    assert "[VALIDATION ERROR]" in err
