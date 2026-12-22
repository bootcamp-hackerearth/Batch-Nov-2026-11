"""Central configuration for RET-CP-05 (Churn Prediction & Retention Workflows)."""

import os
from pathlib import Path


def _load_dotenv(env_path: Path) -> None:
    """Load key=value pairs from .env into os.environ if the file exists."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_ROOT_DIR = Path(__file__).resolve().parent.parent
_load_dotenv(_ROOT_DIR / ".env")

# Core Business & Modeling Rules (TDD Section 19 defaults)
CHURN_DAYS: int = int(os.getenv("CHURN_DAYS", "90"))
ACTIVE_DAYS: int = int(os.getenv("ACTIVE_DAYS", "365"))
SCORE_THRESHOLD: float = float(os.getenv("SCORE_THRESHOLD", "0.65"))
CONTROL_PCT: float = float(os.getenv("CONTROL_PCT", "0.20"))
GUARDRAIL_PCT: float = float(os.getenv("GUARDRAIL_PCT", "0.15"))
PROMOTION_LIFT: float = float(os.getenv("PROMOTION_LIFT", "0.05"))
RANDOM_SEED: int = int(os.getenv("RANDOM_SEED", "42"))

# Secrets / Environment-specific settings loaded from .env
APP_ENV: str = os.getenv("APP_ENV", "development")
API_SECRET_KEY: str = os.getenv("API_SECRET_KEY", "")


class Config:
    """Base Flask & SQLAlchemy configuration."""

    SECRET_KEY: str = os.getenv("SECRET_KEY", API_SECRET_KEY or "dev-insecure-secret")
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    SQLALCHEMY_DATABASE_URI: str = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{(_ROOT_DIR / 'ret_cp_05_dev.db').as_posix()}",
    )
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "http://localhost:5001")
    JSON_SORT_KEYS: bool = False


class DevelopmentConfig(Config):
    """Local development configuration."""

    DEBUG: bool = True


class TestingConfig(Config):
    """Isolated in-memory SQLite configuration for pytest."""

    TESTING: bool = True
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///:memory:"


class ProductionConfig(Config):
    """Production configuration requiring explicit DATABASE_URL."""

    DEBUG: bool = False
    SQLALCHEMY_DATABASE_URI: str = os.getenv("DATABASE_URL", "")


CONFIG_BY_NAME: dict[str, type[Config]] = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


if __name__ == "__main__":
    print(f"CHURN_DAYS={CHURN_DAYS} ({type(CHURN_DAYS).__name__})")
    print(f"ACTIVE_DAYS={ACTIVE_DAYS} ({type(ACTIVE_DAYS).__name__})")
    print(f"SCORE_THRESHOLD={SCORE_THRESHOLD} ({type(SCORE_THRESHOLD).__name__})")
    print(f"CONTROL_PCT={CONTROL_PCT} ({type(CONTROL_PCT).__name__})")
    print(f"GUARDRAIL_PCT={GUARDRAIL_PCT} ({type(GUARDRAIL_PCT).__name__})")
    print(f"PROMOTION_LIFT={PROMOTION_LIFT} ({type(PROMOTION_LIFT).__name__})")
    print(f"RANDOM_SEED={RANDOM_SEED} ({type(RANDOM_SEED).__name__})")
