# S1-T06 – RET-CP-05 User Stories & Acceptance Criteria (F-01 to F-09)

> **Problem Context:** Customers are identified as lapsed only after they stop purchasing, retention offers are generic, early at-risk detection is missing, and high-value customer loss increases reacquisition costs.

## F-01: Centralized Configuration & Data Ingestion (`config` / `data`)
- **User Story:** As a Data Engineer, I want centralized configuration (`CHURN_DAYS`, `ACTIVE_DAYS`, `SCORE_THRESHOLD`, `CONTROL_PCT`, `GUARDRAIL_PCT`, `PROMOTION_LIFT`, `RANDOM_SEED`) and validated customer/order ingestion, so that all retention workflows run reproducibly.
- **Acceptance Criteria:**
  - **Given** default parameters in `config.py` and secrets in `.env`, **When** the app initializes, **Then** all thresholds load without hardcoded credentials.
  - **Given** raw customer and order records, **When** ingestion runs, **Then** rows with missing `customer_id` are rejected and logged.

## F-02: Point-in-Time Behavioral Snapshot Features (`features`)
- **User Story:** As a Data Scientist, I want point-in-time customer behavioral snapshots (`snapshot_feature`: `recency_days`, `frequency_365d`, `monetary_365d`, `avg_basket_365d`, `share_discount_orders_90d`, `email_open_rate_90d`, `app_sessions_30d`, `loyalty_points_balance`, `label_churn`), so that we detect early warning signals before customers fully lapse.
- **Acceptance Criteria:**
  - **Given** historical orders, email logs, and app activity up to `snapshot_date`, **When** feature generation runs, **Then** one `snapshot_feature` record per customer is created with zero future data leakage.

## F-03: Deterministic Churn Prediction Model Training (`models`)
- **User Story:** As a Data Scientist, I want to train and evaluate a churn classification model on `snapshot_feature` history using `RANDOM_SEED`, so that at-risk customers are identified early and consistently.
- **Acceptance Criteria:**
  - **Given** labeled `snapshot_feature` records, **When** model training runs, **Then** evaluation metrics (AUC, Precision, Recall) are logged and a versioned model artifact is saved.

## F-04: Weekly Churn Risk Scoring & Explainability (`scoring`)
- **User Story:** As a Retention Manager, I want weekly churn probability scores (`score`: `churn_probability`, `reason_1`, `reason_2`, `reason_3`, `model_version`) generated for every active customer, so that I understand who is at risk and why.
- **Acceptance Criteria:**
  - **Given** a trained model and current customer snapshot, **When** weekly scoring runs, **Then** each customer receives a `churn_probability` between 0 and 1 and top 3 human-readable churn drivers.

## F-05: Targeted Retention Journey Assignment (`journeys`)
- **User Story:** As a Marketing Specialist, I want high-risk customers (`churn_probability >= SCORE_THRESHOLD`) enrolled into personalized retention journeys (`journey_assignment`) with tailored `offer_code`s, so that offers are relevant rather than generic.
- **Acceptance Criteria:**
  - **Given** customers exceeding `SCORE_THRESHOLD`, **When** journey assignment runs, **Then** eligible customers receive a tailored `offer_code` matched to their primary churn driver and duplicate active enrollments are blocked.

## F-06: Randomized Control Holdout Group (`journeys`)
- **User Story:** As a Data Scientist, I want `CONTROL_PCT` of eligible high-risk customers assigned to a holdout `control` group without promotional offers, so that we can measure true incremental retention lift.
- **Acceptance Criteria:**
  - **Given** high-risk customers entering a campaign, **When** group assignment executes with `RANDOM_SEED`, **Then** `CONTROL_PCT` are labeled `group="control"` (no offer) and the rest `group="treatment"`.

## F-07: Promotional Budget & Margin Guardrails (`journeys`)
- **User Story:** As a Finance Analyst, I want budget and margin guardrails (`GUARDRAIL_PCT`, `PROMOTION_LIFT`) enforced during journey assignment, so that retention discounts do not erode unit profitability.
- **Acceptance Criteria:**
  - **Given** projected discount spend or margin impact exceeds `GUARDRAIL_PCT`, **When** journey assignment evaluates a batch, **Then** excess discount issuance is capped or flagged before dispatch.

## F-08: 90-Day Retention Outcome & Lift Tracking (`reporting`)
- **User Story:** As a Retention Manager, I want 90-day post-campaign retention (`retained_90d`) compared between treatment and control groups, so that I can verify which retention journeys prevent high-value customer loss.
- **Acceptance Criteria:**
  - **Given** completed 90-day journey windows, **When** the retention report runs, **Then** `retained_90d` rates for `treatment` vs. `control` and net lift vs. `PROMOTION_LIFT` are calculated per `campaign_id`.

## F-09: Campaign ROI & Reacquisition Savings Summary (`reporting`)
- **User Story:** As a Finance Analyst, I want an executive ROI report summarizing offers issued, incremental retained revenue, discount cost, and avoided reacquisition cost, so that leadership can scale profitable retention workflows.
- **Acceptance Criteria:**
  - **Given** scored and tracked campaign cohorts, **When** the summary report command executes, **Then** a clean tabular report prints per campaign and `model_version` with zero null metrics.
