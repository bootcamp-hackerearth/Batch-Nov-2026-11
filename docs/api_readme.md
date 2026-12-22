# RET-CP-05 Sprint 2 API Documentation (`W5D5`)

**Base URL:** `http://127.0.0.1:5000`  
**Envelope:** All JSON responses follow `{"status": "success" | "error", "data": ..., "message": "..."}`.

---

## 1. TDD Section 14 Endpoints (`/api/v1`)

| Method | Endpoint | Purpose | Success | Error Codes |
|---|---|---|---|---|
| `GET` | `/health` | Service health check | `200 OK` | — |
| `POST` | `/api/v1/training-runs` | Trigger churn model training & register active version | `201 Created` | `400`, `409` (run in progress or duplicate version), `422` |
| `GET` | `/api/v1/models/latest/metrics` | Fetch metrics for latest active model | `200 OK` | `404` (no active model) |
| `GET` | `/api/v1/customers/<customer_id>/score` | Fetch latest weekly score + 3 drivers | `200 OK` | `400`, `404` (unknown or inactive customer) |
| `POST` | `/api/v1/campaigns` | Create retention campaign & deterministic control split | `201 Created` | `400`, `409` (duplicate campaign), `422` (`control_pct` not in `10..50`) |
| `GET` | `/api/v1/campaigns/<campaign_id>/uplift` | Compute 90-day treatment vs. control uplift + 95% CI | `200 OK` | `404` (unknown campaign), `422` (no labeled outcomes) |

---

## 2. Running Migrations & Server Locally

```bash
# 1. Configure .env from .env.example (set DATABASE_URL and SECRET_KEY)
cp .env.example .env

# 2. Apply Flask-Migrate migrations to MySQL
flask --app churn.app:create_app db upgrade

# 3. Start the API server
flask --app churn.app:create_app run --debug
```

---

## 3. Viva Q&A Prep (5 TDD Section 14 Endpoints)

1. **Why does `POST /api/v1/training-runs` return `409 Conflict` when a run is active?**  
   Two concurrent training jobs would race on model artifacts and active-model flags. A thread lock / state guard returns `409` immediately instead of corrupting `model_registry`.
2. **Why does `GET /api/v1/models/latest/metrics` return `404` instead of `200` with `null`?**  
   Per REST status-code rules, clients branch on the HTTP code; if no active model exists, `404 Not Found` accurately signals the missing resource.
3. **Why does `GET /api/v1/customers/<id>/score` return `404` for inactive customers (`frequency_365d == 0`)?**  
   Rule `F-05` restricts weekly scoring to active customers (`>= 1` purchase in 365 days), so an inactive customer has no valid active score.
4. **Why does `POST /api/v1/campaigns` return `422` when `control_pct` is outside `10..50`?**  
   The JSON body is syntactically valid (`400` would mean malformed JSON), but `control_pct` violates Rule `R-05`'s domain range, making `422 Unprocessable Entity` the exact status code.
5. **How does `GET /api/v1/campaigns/<id>/uplift` ensure reproducible cohort evaluation?**  
   Cohorts were split deterministically using `random.Random(RANDOM_SEED)` at assignment time, and uplift + 95% CI are computed via `compute_uplift_ci()` over `retained_90d` outcomes.
