import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    DATABASE_URL = os.environ.get("DATABASE_URL")
    TRAINING_DATA_FILE = os.environ.get(
        "TRAINING_DATA_FILE",
        str(PROJECT_ROOT / "data" / "snapshot_features.csv")
    )
    MODEL_DIRECTORY = os.environ.get(
        "MODEL_DIRECTORY",
        str(PROJECT_ROOT / "saved_models")
    )
