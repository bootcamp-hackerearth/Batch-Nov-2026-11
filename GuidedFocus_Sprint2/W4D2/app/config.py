import os

class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "local-dev-only")
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///guided_day2.db")

class DevelopmentConfig(BaseConfig):
    DEBUG = True

class TestingConfig(BaseConfig):
    TESTING = True

class ProductionConfig(BaseConfig):
    DEBUG = False

CONFIGS = {"development": DevelopmentConfig, "testing": TestingConfig, "production": ProductionConfig}