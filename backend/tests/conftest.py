import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Point config at a disposable SQLite DB before importing app.main.
TEST_DB_PATH = Path(__file__).parent / "test_scholalens.db"
TEST_UPLOAD_DIR = Path(__file__).parent / "test_uploads"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["JWT_SECRET_KEY"] = "test-secret-key-for-pytest-only-at-least-32-chars"
os.environ["UPLOAD_DIR"] = str(TEST_UPLOAD_DIR)

from app.core.config import get_settings

get_settings.cache_clear()

from app.db.base import Base
from app.db.session import get_db
import app.models  # noqa: F401
from app.main import app


@pytest.fixture()
def db_session():
    TEST_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()
        if TEST_UPLOAD_DIR.exists():
            for file in TEST_UPLOAD_DIR.iterdir():
                if file.is_file():
                    file.unlink(missing_ok=True)


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def register_and_get_headers(client: TestClient, email: str = "ananya@university.edu") -> tuple[dict, str]:
    resp = client.post(
        "/api/auth/researcher/register",
        json={
            "fullName": "Dr. Ananya Rao",
            "email": email,
            "institutionName": "State Institute of Technology",
            "department": "Computer Science",
            "researchArea": "NLP & RAG",
            "password": "StrongPassword123!",
            "confirmPassword": "StrongPassword123!",
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    return {"Authorization": f"Bearer {data['token']}"}, data["user"]["id"]
