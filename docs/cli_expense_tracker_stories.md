# S1-T05 – Guided Hands-On: CLI Expense Tracker User Stories

## US-01: Add a New Expense
- **Story:** As a CLI user, I want to add an expense with an amount, category, date, and note, so that I can record my daily spending.
- **Acceptance Criteria:**
  - **Given** the CLI app is running, **When** I enter `add --amount 250 --category Food --note "Lunch"`, **Then** the expense is saved with a unique ID and date, and a confirmation message prints.
  - **Given** a negative or non-numeric amount, **When** I submit the command, **Then** a validation error is displayed and nothing is saved.

## US-02: View All Expenses
- **Story:** As a CLI user, I want to list all recorded expenses in a formatted table, so that I can review my spending history at a glance.
- **Acceptance Criteria:**
  - **Given** at least one expense exists, **When** I run `list`, **Then** all expenses display with ID, Date, Category, Amount, and Note sorted newest first.
  - **Given** no expenses exist, **When** I run `list`, **Then** the CLI prints `"No expenses recorded yet."`

## US-03: Filter Expenses by Category or Month
- **Story:** As a CLI user, I want to filter expenses by category or month, so that I can inspect spending in specific areas.
- **Acceptance Criteria:**
  - **Given** expenses across multiple categories, **When** I run `list --category Food`, **Then** only expenses matching `Food` (case-insensitive) are displayed.

## US-04: View Spending Summary & Total
- **Story:** As a CLI user, I want to see my total spending and category-wise breakdown for a given month, so that I can track my budget.
- **Acceptance Criteria:**
  - **Given** expenses exist for `2026-12`, **When** I run `summary --month 2026-12`, **Then** total spend per category and the overall monthly total are displayed to two decimal places.

## US-05: Delete an Expense by ID
- **Story:** As a CLI user, I want to delete an expense using its ID, so that I can remove duplicate or mistaken entries.
- **Acceptance Criteria:**
  - **Given** an expense with ID `4` exists, **When** I run `delete 4`, **Then** the entry is removed and `"Expense #4 deleted"` is displayed.
  - **Given** ID `999` does not exist, **When** I run `delete 999`, **Then** the CLI outputs `"Expense ID 999 not found."`
