from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.db import Base, get_db
from app.main import app


TEST_DATABASE_URL = "sqlite:///./test_fastapi_shop.db"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


@pytest.fixture(scope="session", autouse=True)
def cleanup_test_db():
    yield
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()
    db_file = Path("test_fastapi_shop.db")
    if db_file.exists():
        db_file.unlink()


@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client():
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def auth_headers(client: TestClient):
    register_data = {
        "email": "user1@test.com",
        "password": "12345678",
    }

    client.post("/api/v1/auth/register", json=register_data)
    response = client.post("/api/v1/auth/login", json=register_data)

    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
