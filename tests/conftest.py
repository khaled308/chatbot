import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.dependencies import get_db
from core.database import Base
from core.security import password_hasher
from main import app
from models import Conversation, User
from services import chat as chat_service


@pytest.fixture()
def session_factory():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.drop_all(engine)


@pytest.fixture()
def db(session_factory):
    with session_factory() as session:
        yield session


@pytest.fixture()
def client(session_factory, monkeypatch):
    def override_get_db():
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    monkeypatch.setattr(chat_service, "SessionLocal", session_factory)
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def user(db):
    user = User(
        name="Khaled",
        email="khaled@example.com",
        password_hash=password_hasher.hash("user12345"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture()
def other_user(db):
    user = User(
        name="Other",
        email="other@example.com",
        password_hash=password_hasher.hash("other12345"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture()
def conversation(db, user):
    conversation = Conversation(title="Docker setup", user_id=user.id)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


@pytest.fixture()
def auth_headers(client, user):
    response = client.post(
        "/auth/login",
        json={"email": user.email, "password": "user12345"},
    )
    return {"Authorization": f"Bearer {response.json()['access_token']}"}
