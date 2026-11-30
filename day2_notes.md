# W1D2 – Agile & Scrum Essentials (Study Notes)

## 1. What is Agile & Scrum?
- **Agile:** An iterative software delivery mindset focused on shipping working increments early, gathering feedback, and adapting to change rather than building everything upfront (Waterfall).
- **Scrum:** A lightweight Agile framework that organizes work into fixed-length cycles called **Sprints** (1–4 weeks) to deliver usable product increments.

## 2. Core Scrum Roles
- **Product Owner (PO):** Owns the **Product Backlog**, defines user stories and acceptance criteria, and prioritizes features based on business value.
- **Scrum Master:** Facilitates Scrum events, removes blockers, and coaches the team on Scrum practices.
- **Developers (Pod Team):** Self-organizing engineers who estimate, build, test, and deliver the Sprint Backlog items.

## 3. Scrum Artifacts & Commitments
- **Product Backlog** *(Commitment: Product Goal)*: Ordered list of everything needed in the product (Features F-01 to F-09).
- **Sprint Backlog** *(Commitment: Sprint Goal)*: Subset of backlog items selected for the current Sprint plus the daily execution plan.
- **Increment** *(Commitment: Definition of Done)*: Working, tested, pushed code that meets all acceptance criteria.

## 4. Scrum Events (Ceremonies)
- **Sprint Planning:** Team selects high-priority backlog items and breaks them into tasks.
- **Daily Stand-up (15 min):** Quick sync answering: *What did I complete yesterday? What am I doing today? Any blockers?*
- **Sprint Review:** Demo working software to stakeholders and gather feedback.
- **Sprint Retrospective:** Team reflects on what went well, what didn't, and one improvement for the next Sprint.

## 5. User Stories & Acceptance Criteria
- **User Story Format:**
  > *As a `<role>`, I want `<goal/capability>`, so that `<business value>`.*
- **INVEST Principle:** Independent, Negotiable, Valuable, Estimable, Small, Testable.
- **Acceptance Criteria (Given / When / Then):**
  - **Given** an initial context/state,
  - **When** an action occurs,
  - **Then** an observable outcome must happen.

## 6. Practical Application in RET-CP-05
- **Project:** Retail Customer Churn Prediction & Retention Workflows (`RET-CP-05`).
- **Personas:** Retention Manager, Data Scientist, Marketing Operations, Finance Analyst.
- **Example Story (F-01 / Snapshot Features):**
  - *As a Data Scientist, I want customer recency, frequency, and monetary metrics computed per snapshot date, so that I can train an accurate churn prediction model.*
  - **Acceptance Criteria:** Given raw order and engagement logs, when the snapshot pipeline runs for a target date, then `snapshot_feature` records are generated with `recency_days`, `frequency_365d`, and `monetary_365d` without null customer IDs.
