# External Review 2 — PowerShell Cheat Sheet (Campaign Uplift Analysis & `ret_cp_05_dev.db`)

All commands below are tested in **Windows PowerShell 5.1** from the repo root (`Batch-Nov-2026-11/`).

---

## 3 Mistakes Fixed From the Original Cheat Sheet
1. **Column name mismatch:** In SQLite/MySQL, the column in `journey_assignment` is `[group]` (SQL `"group"`), **not** `cohort_group`. (`cohort_group` is only the Python attribute on `churn.orm_models.JourneyAssignment`.)
2. **PowerShell quote escaping:** `\"` inside `python -c "..."` breaks in PowerShell 5.1. Use parameterized queries (`?`) or SQLite bracket quoting (`[group]`).
3. **Status code accuracy:** A **non-existent** `campaign_id` returns **`404`**. A **newly created** campaign with no labeled `retained_90d` outcomes returns **`422`**, *not* `404`.

---

## 1. View Tables & Row Counts
```powershell
python -c "import sqlite3; con = sqlite3.connect('ret_cp_05_dev.db'); cur = con.cursor(); tables = [r[0] for r in cur.execute('SELECT name FROM sqlite_master WHERE type=? ORDER BY name', ('table',))]; print('TABLES:', tables); [print(f'{t:22s}:', cur.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]) for t in tables]; con.close()"
```

## 2. Inspect Table Schema (Columns, Types, Not-Null, PK)
```powershell
python -c "import sqlite3; con = sqlite3.connect('ret_cp_05_dev.db'); [print(r) for r in con.execute('PRAGMA table_info(journey_assignment)')]; con.close()"
```
*(Swap `journey_assignment` for `score`, `snapshot_feature`, or `model_registry`.)*

## 3. View All Rows in a Table (Formatted JSON)
```powershell
python -c "import sqlite3, json; con = sqlite3.connect('ret_cp_05_dev.db'); con.row_factory = sqlite3.Row; rows = [dict(r) for r in con.execute('SELECT * FROM journey_assignment')]; print(json.dumps(rows, indent=2, default=str)); con.close()"
```

## 4. Campaign & Cohort Breakdown (Best for Uplift Q&A)
```powershell
python -c "import sqlite3; con = sqlite3.connect('ret_cp_05_dev.db'); q = 'SELECT campaign_id, [group], COUNT(*) AS total, SUM(CASE WHEN retained_90d IS NOT NULL THEN 1 ELSE 0 END) AS labeled, ROUND(AVG(retained_90d), 4) AS ret_rate FROM journey_assignment GROUP BY campaign_id, [group] ORDER BY campaign_id, [group]'; [print(r) for r in con.execute(q)]; con.close()"
```

## 5. Filter Rows for One Campaign (`CMP-2026-Q4-01`)
```powershell
python -c "import sqlite3, json; con = sqlite3.connect('ret_cp_05_dev.db'); con.row_factory = sqlite3.Row; rows = [dict(r) for r in con.execute('SELECT * FROM journey_assignment WHERE campaign_id = ?', ('CMP-2026-Q4-01',))]; print(json.dumps(rows, indent=2, default=str)); con.close()"
```

## 6. View Latest Model Registry & Scores
```powershell
python -c "import sqlite3, json; con = sqlite3.connect('ret_cp_05_dev.db'); con.row_factory = sqlite3.Row; print('MODELS:', json.dumps([dict(r) for r in con.execute('SELECT * FROM model_registry ORDER BY id DESC LIMIT 5')], indent=2, default=str)); print('SCORES:', json.dumps([dict(r) for r in con.execute('SELECT * FROM score ORDER BY id DESC LIMIT 5')], indent=2, default=str)); con.close()"
```

## 7. Seed Labeled Outcomes for `CMP-2026-Q4-01` (Re-runnable)
```powershell
python -c "from churn.app import create_app; from churn.extensions import db; from churn.orm_models import JourneyAssignment; app = create_app(); ctx = app.app_context(); ctx.push(); db.create_all(); cid = 'CMP-2026-Q4-01'; JourneyAssignment.query.filter_by(campaign_id=cid).delete(); rows = [*(JourneyAssignment(campaign_id=cid, customer_id=f'CUST-{i}', cohort_group='treatment', offer_code='SAVE10', entered_at='2026-12-01', retained_90d=(i <= 106)) for i in range(101, 109)), JourneyAssignment(campaign_id=cid, customer_id='CUST-109', cohort_group='control', offer_code=None, entered_at='2026-12-01', retained_90d=True), JourneyAssignment(campaign_id=cid, customer_id='CUST-110', cohort_group='control', offer_code=None, entered_at='2026-12-01', retained_90d=False)]; db.session.add_all(rows); db.session.commit(); print('Seeded:', len(rows))"
```

## 8. Run `compute_uplift_ci()` Directly on the DB Rows
```powershell
python -c "from churn.app import create_app; from churn.orm_models import JourneyAssignment; from churn.reporting.uplift import compute_uplift_ci; app = create_app(); ctx = app.app_context(); ctx.push(); rows = JourneyAssignment.query.filter_by(campaign_id='CMP-2026-Q4-01').all(); print(compute_uplift_ci([r.to_dict() for r in rows]))"
```

## 9. Demo the Uplift Endpoint Without Starting a Server (`200`, `404`, `422`)
```powershell
python -c "from churn.app import create_app; c = create_app().test_client(); print('200:', c.get('/api/v1/campaigns/CMP-2026-Q4-01/uplift').status_code, c.get('/api/v1/campaigns/CMP-2026-Q4-01/uplift').get_json()); print('404:', c.get('/api/v1/campaigns/NO-SUCH-CMP/uplift').status_code, c.get('/api/v1/campaigns/NO-SUCH-CMP/uplift').get_json())"
```

## 10. Quick Demo Against Running Flask Server (`flask --app churn.app:create_app run --debug`)
```powershell
Invoke-RestMethod -Uri http://127.0.0.1:5000/api/v1/campaigns/CMP-2026-Q4-01/uplift | ConvertTo-Json -Depth 5
```

## 11. Run Uplift & Week 5 Tests Live
```powershell
pytest -v churn/tests/test_uplift.py churn/tests/test_week5_acceptance.py
```

## 12. Verify No Offer Code Leaks Into Control Group (Rule R-05 / R-07 Check)
```powershell
python -c "import sqlite3; con = sqlite3.connect('ret_cp_05_dev.db'); bad = con.execute('SELECT * FROM journey_assignment WHERE [group]=? AND offer_code IS NOT NULL', ('control',)).fetchall(); print('Control rows with offer_code (should be 0):', len(bad)); con.close()"
```

## 13. Delete a Test Campaign Cleanly (Reset After Live Demo)
```powershell
python -c "import sqlite3; con = sqlite3.connect('ret_cp_05_dev.db'); cur = con.execute('DELETE FROM journey_assignment WHERE campaign_id = ?', ('CMP-DEMO-TEST',)); con.commit(); print('Deleted rows:', cur.rowcount); con.close()"
```
