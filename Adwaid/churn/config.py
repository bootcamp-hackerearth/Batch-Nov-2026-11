import os
from dotenv import load_dotenv

load_dotenv()

CHURN_DAYS = int(os.getenv("CHURN_DAYS", "90"))
ACTIVE_DAYS = int(os.getenv("ACTIVE_DAYS", "365"))
SCORE_THRESHOLD = float(os.getenv("SCORE_THRESHOLD", "0.60"))
CONTROL_PCT = float(os.getenv("CONTROL_PCT", "20"))
GUARDRAIL_PCT = float(os.getenv("GUARDRAIL_PCT", "0.08"))
PROMOTION_LIFT = float(os.getenv("PROMOTION_LIFT", "1.10"))
RANDOM_SEED = int(os.getenv("RANDOM_SEED", "42"))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:1234@localhost/churn_db",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False