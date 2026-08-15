import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database.connection import Base
from app.utils.dependencies import get_db
from app.database.seed import run_seed

TEST_DATABASE_URL = "sqlite:///./test_swasthyasetu.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session")
def db():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    run_seed(session)
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="session")
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def patient_token(client):
    response = client.post(
        "/api/auth/login",
        data={"username": "patient@demo.com", "password": "Demo@1234"},
    )
    assert response.status_code == 200, f"patient login failed: {response.text}"
    return response.json()["access_token"]


@pytest.fixture(scope="session")
def asha_token(client):
    response = client.post(
        "/api/auth/login",
        data={"username": "asha@demo.com", "password": "Demo@1234"},
    )
    assert response.status_code == 200, f"asha login failed: {response.text}"
    return response.json()["access_token"]


@pytest.fixture(scope="session")
def phc_token(client):
    response = client.post(
        "/api/auth/login",
        data={"username": "phc@demo.com", "password": "Demo@1234"},
    )
    assert response.status_code == 200, f"phc login failed: {response.text}"
    return response.json()["access_token"]
