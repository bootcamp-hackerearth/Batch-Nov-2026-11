import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def _get_int(key: str, default: int) -> int:
    val = os.getenv(key)
    if val is None or val.strip() == "":
        return default
    return int(val)


def _get_float(key: str, default: float) -> float:
    val = os.getenv(key)
    if val is None or val.strip() == "":
        return default
    return float(val)


CHURN_DAYS: int = _get_int("CHURN_DAYS", 90)
ACTIVE_DAYS: int = _get_int("ACTIVE_DAYS", 365)
SCORE_THRESHOLD: float = _get_float("SCORE_THRESHOLD", 0.60)
CONTROL_PCT: float = _get_float("CONTROL_PCT", 0.20)
GUARDRAIL_PCT: float = _get_float("GUARDRAIL_PCT", 0.08)
PROMOTION_LIFT: float = _get_float("PROMOTION_LIFT", 1.10)
RANDOM_SEED: int = _get_int("RANDOM_SEED", 42)