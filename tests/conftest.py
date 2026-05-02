import os
import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel

os.environ["DATABASE_URL"] = "sqlite:///test.db"
os.environ["DATA_DIR"] = "./test_data"
os.environ["API_KEY"] = ""

from app import create_app
from app.dependencies import engine
from app.middleware import limiter


@pytest.fixture(autouse=True)
def setup_db(tmp_path):
    os.environ["DATA_DIR"] = str(tmp_path)
    from app.config import DATA_DIR  # noqa
    import app.config
    app.config.DATA_DIR = str(tmp_path)

    SQLModel.metadata.create_all(engine)
    yield
    SQLModel.metadata.drop_all(engine)


@pytest.fixture
def client():
    limiter.reset()
    app = create_app()
    with TestClient(app) as c:
        yield c


@pytest.fixture
def auth_client():
    limiter.reset()
    os.environ["API_KEY"] = "test-secret-key"
    import app.config
    app.config.API_KEY = "test-secret-key"

    app_instance = create_app()
    with TestClient(app_instance) as c:
        yield c

    os.environ["API_KEY"] = ""
    app.config.API_KEY = ""


@pytest.fixture
def auth_headers():
    return {"Authorization": "Bearer test-secret-key"}
