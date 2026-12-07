# Day 14 Notes — Documentation, Packaging & Repo Hygiene (W3D4 / S1-T40)

## Core Concepts

- **`README.md` Structure**: A strong project `README.md` answers *what* the project solves, *how* folders are organized, *how* to set it up from scratch, *how* to run tests/demos, and *what* business rules govern it.
- **`.env` vs. `.env.example`**: `.env` holds real local secrets and environment settings (never committed to Git); `.env.example` is a safe template committed to the repo showing which keys are needed.
- **`.gitignore` Hygiene**: Keeps generated artifacts, virtual environments, and secrets out of Git history (`.env`, `.venv/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`).
- **`requirements.txt`**: Pins or lists the exact third-party packages (`pytest`, `lightgbm`, `requests`, `mypy`) so anyone can reproduce the environment with `pip install -r requirements.txt`.
- **Clean Docstrings**: Short Google-style docstrings on modules, classes, and functions explain *why* and *what* inputs/outputs/errors to expect without cluttering the code.
