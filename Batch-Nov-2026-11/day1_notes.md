# W1D1 Personal Notes: Git & GitHub Fundamentals

## 1. What GIT & Github Is & Why We Use It
- **Git** is a version control tool that saves commits of code changes on my laptop so I can track history and undo mistakes.
- **GitHub** hosts Git repositories online so a team can share code, work on separate branches off `main`, and review changes using Pull Requests without overwriting each other's files.

## 2. Core Commands & Concepts Covered Today
- **Starting & Joining Repositories:**
  - `git init`: Turns a fresh or existing local project folder into a Git repository.
  - `git clone <url>`: Downloads an existing GitHub repository onto my laptop.
- **Everyday Git Workflow:**
  - **Tracked vs. Untracked Files:** Git only tracks files added to staging.
  - `git add <file>` / `git add .` (recursive add): Moves changes into the staging area.
  - `git commit -m "message"`: Saves a permanent local snapshot of staged changes.
  - `git pull`: Downloads and merges the latest changes from GitHub (`origin`).
  - `git push`: Uploads local commits to my remote branch on GitHub.
- **Managing Files, Mistakes & History:**
  - `git mv` / `git rm`: Renames, moves, or deletes tracked files cleanly.
  - Backing out changes (`git restore` / `git reset`): Reverts unwanted edits or unstages files safely.
  - `git log` & **Git Aliases**: `git log` views commit history; aliases create short commands for frequent Git actions.
- **Keeping the Repo Clean:**
  - **`.gitignore`**: Tells Git to ignore unwanted files/folders (like `.env`, `__pycache__/`, or logs) so secrets and clutter are never pushed.
  - **Cleanup & Back to Origin**: Deleting merged feature branches and pulling the updated `main` branch keeps local work aligned with GitHub.

## 3. Summary in 4 Points
1. Git tracks code versions locally via commits, while GitHub enables online sharing and Pull Request reviews.
2. Staging (`git add`) groups clean, intentional changes before committing them.
3. Working on personal sub-branches off `main` prevents pod members from overwriting each other's code.
4. `.gitignore` keeps secrets and temporary files out of version control.

## 4. How This Will Be Applied in RET-CP-05
In **RET-CP-05** (Churn Prediction & Retention Workflows), our 5-member pod will use Git and GitHub to:
- Initialize the shared repository, add the project folder structure, and commit the `README.md` problem statement (`S1-T03`).
- Isolate each member's daily work on separate sub-branches off `main` (e.g., `adwaid/day1-git-github`) and merge clean updates via Pull Requests.
- Protect `.env` secrets with `.gitignore` while building `config.py`, customer data classes, churn models, and retention workflows across the sprint.

## 5. Doubts / Questions for Pod or Trainer
- Where can we find TDD Section 19 (configuration defaults) and TDD Section 20 (project folder structure)?
- Should personal notes and guided exercises stay in a trainee subfolder on our personal sub-branches while only shared RET-CP-05 files are merged into `main`?
-
