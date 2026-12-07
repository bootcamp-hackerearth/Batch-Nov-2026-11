# Day 15 Notes — End-to-End CLI Demo, Integration & Sprint 1 Wrap-Up (W3D5 / S1-T43)

## CLI Design & Exit Codes (`argparse`)

- **`argparse` Entrypoint**: Exposes flags (`--snapshot-date`, `--invalid`) on `python -m churn.cli` so the entire pipeline runs from one repeatable terminal command.
- **Exit Codes**:
  - `0` = success (all stages T-01 through T-08 completed cleanly).
  - `1` = validation or business-rule error (caught via `try / except`, prints `[VALIDATION ERROR]` to `stderr` without an unhandled Python traceback).

---

## End-to-End Pipeline Stages (`T-01`–`T-08`)

- **T-01**: Load config thresholds (`CHURN_DAYS`, `ACTIVE_DAYS`, `SCORE_THRESHOLD`, `CONTROL_PCT`, `GUARDRAIL_PCT`, `RANDOM_SEED`).
- **T-02**: Sample customer & order ingestion (`build_customer_index`).
- **T-03**: Leak-free `SnapshotFeature` generation (`compute_customer_features` strictly `<= snapshot_date`, Rule R-02).
- **T-04**: `BaselineChurnModel` vs. `LightGBMChurnClassifier` promotion check (Rule R-03: `>= 10%` top-decile lift).
- **T-05**: `Score` generation with top 3 churn drivers (`format_alert()`).
- **T-06**: Journey enrollment enforcing Rules R-04 (score & tier eligibility), R-05 (20% control holdout), and R-07 (opt-out block).
- **T-07**: Campaign cost guardrail check enforcing Rule R-06 (`offer_cost <= 8%` of expected value saved).
- **T-08**: 90-day net retention uplift & 95% confidence interval (`compute_uplift_ci`).

---

## Sprint 1 Review Demo & 5-Question Viva Checklist

1. **Problem & Architecture**: Explain why leak-free snapshots (`<= D`) prevent target leakage in retail churn prediction.
2. **Core Python & OOP**: Show `BaseChurnModel` polymorphism (`BaselineChurnModel` vs. `LightGBMChurnClassifier`) and `CampaignCohort` dunders.
3. **Rule Enforcement**: Run `python -m churn.cli --invalid` to demonstrate `[VALIDATION ERROR]` handling and exit code `1`.
4. **Testing**: Run `pytest -v` to show all unit and boundary tests passing.
5. **Repo Hygiene**: Show `README.md`, `.env.example`, `.gitignore`, and `requirements.txt`.
