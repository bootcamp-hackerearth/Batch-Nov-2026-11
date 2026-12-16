# RET-CP-05 Collaboration Guide (`python-core`)

## Branching & PR Rules
1. **Always branch off `python-core`** (never `main` and never commit directly to `python-core`):
   ```bash
   git checkout python-core
   git pull origin python-core
   git checkout -b feat/py-0X-short-name
   ```
2. **Edit ONLY your 2 assigned files** (one module under `churn/` + its test file under `tests/`). Do **not** modify `churn/config.py`, `churn/sample_data.py`, `main.py`, or `tests/test_smoke.py`.
3. **Keep all function signatures and return dict keys locked** to the docstrings in `python-core`.
4. **Open your Pull Request targeting `python-core`**, **NOT `main`**.

## Module Ownership
| Owner | Module File | Test File | Scope |
|---|---|---|---|
| **PY-01** | `churn/data_features.py` | `tests/test_data_features.py` | F-01, F-02, R-01, R-02 (T-01, T-02) |
| **PY-02** | `churn/model_gate.py` | `tests/test_model_gate.py` | F-03, R-03 (T-03, T-04) |
| **PY-03** | `churn/scoring.py` | `tests/test_scoring.py` | F-05, BR-01 |
| **PY-04** | `churn/journeys.py` | `tests/test_journeys.py` | F-06, F-07, R-04, R-05, R-07 (T-05, T-06) |
| **PY-05** | `churn/reporting.py` | `tests/test_reporting.py` | F-08, F-09, R-06 (T-07, T-08) |

## Local Verification
```bash
python main.py
python -m pytest -v
```
