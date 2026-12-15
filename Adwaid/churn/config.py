import os

CHURN_DAYS = int(os.getenv("CHURN_DAYS", "90"))
ACTIVE_DAYS = int(os.getenv("ACTIVE_DAYS", "30"))
SCORE_THRESHOLD = float(os.getenv("SCORE_THRESHOLD", "0.60"))
CONTROL_PCT = float(os.getenv("CONTROL_PCT", "0.20"))
GUARDRAIL_PCT = float(os.getenv("GUARDRAIL_PCT", "0.08"))
PROMOTION_LIFT = float(os.getenv("PROMOTION_LIFT", "0.02"))
RANDOM_SEED = int(os.getenv("RANDOM_SEED", "42"))

class Config:
    SQLALCHEMY_DATABASE_URI = \
        "mysql+pymysql://root:1234@localhost/churn_db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
