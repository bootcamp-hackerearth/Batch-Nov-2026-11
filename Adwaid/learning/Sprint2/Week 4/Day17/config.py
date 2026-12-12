import os

from dotenv import load_dotenv

load_dotenv()

CHURN_DAYS = int(os.getenv("CHURN_DAYS", "90"))
ACTIVE_DAYS = int(os.getenv("ACTIVE_DAYS", "30"))
SCORE_THRESHOLD = float(os.getenv("SCORE_THRESHOLD", "0.60"))
CONTROL_PCT = float(os.getenv("CONTROL_PCT", "0.20"))
GUARDRAIL_PCT = float(os.getenv("GUARDRAIL_PCT", "0.08"))
PROMOTION_LIFT = float(os.getenv("PROMOTION_LIFT", "0.02"))
RANDOM_SEED = int(os.getenv("RANDOM_SEED", "42"))





class Config:

    SECRET_KEY = os.getenv(
        "SECRET_KEY"
    )

    APP_NAME = os.getenv(
        "APP_NAME"
    )

    DEBUG = os.getenv(
        "DEBUG"
    ) == "True"
    


if __name__ == "__main__":
    sample_config = {
        "CHURN_DAYS": CHURN_DAYS,
        "ACTIVE_DAYS": ACTIVE_DAYS,
        "SCORE_THRESHOLD": SCORE_THRESHOLD,
        "CONTROL_PCT": CONTROL_PCT,
        "GUARDRAIL_PCT": GUARDRAIL_PCT,
        "PROMOTION_LIFT": PROMOTION_LIFT,
        "RANDOM_SEED": RANDOM_SEED,
    }
    print("Sample Config:", sample_config)