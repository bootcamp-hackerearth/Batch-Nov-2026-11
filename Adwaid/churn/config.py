import os
from pathlib import Path

env_file = Path(__file__).resolve().parent.parent / ".env"
if env_file.exists():
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

CHURN_DAYS: int = int(os.getenv("CHURN_DAYS", "90"))
ACTIVE_DAYS: int = int(os.getenv("ACTIVE_DAYS", "365"))
SCORE_THRESHOLD: float = float(os.getenv("SCORE_THRESHOLD", "0.60"))
CONTROL_PCT: float = float(os.getenv("CONTROL_PCT", "0.20"))
GUARDRAIL_PCT: float = float(os.getenv("GUARDRAIL_PCT", "0.08"))
PROMOTION_LIFT: float = float(os.getenv("PROMOTION_LIFT", "0.10"))
RANDOM_SEED: int = int(os.getenv("RANDOM_SEED", "42"))

API_KEY: str = os.getenv("RETENTION_API_KEY", "")

if __name__ == "__main__":
    print("CHURN_DAYS:", CHURN_DAYS)
    print("ACTIVE_DAYS:", ACTIVE_DAYS)
    print("SCORE_THRESHOLD:", SCORE_THRESHOLD)
    print("CONTROL_PCT:", CONTROL_PCT)
    print("GUARDRAIL_PCT:", GUARDRAIL_PCT)
    print("PROMOTION_LIFT:", PROMOTION_LIFT)
    print("RANDOM_SEED:", RANDOM_SEED)