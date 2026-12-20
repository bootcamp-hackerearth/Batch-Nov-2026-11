import pytest
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from app import create_app
from app.models import Base

@pytest.fixture
def test_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    Base.metadata.create_all(engine)

    yield engine
    engine.dispose()

@pytest.fixture
def client(test_engine):
    app = create_app({"TESTING": True})
    app.extensions["database_engine"] = test_engine

    with app.test_client() as test_client:
        yield test_client