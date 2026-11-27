import pytest

from app import create_app
from app.extensions import db
from config import Config


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SECRET_KEY = "test-secret"


@pytest.fixture
def app():
    app = create_app(TestConfig)
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def register(client, username="alice", email="alice@example.com", password="password123"):
    return client.post(
        "/register",
        data={"username": username, "email": email, "password": password, "confirm": password},
        follow_redirects=True,
    )


def login(client, email="alice@example.com", password="password123"):
    return client.post("/login", data={"email": email, "password": password}, follow_redirects=True)


def add_expense(client, title="Lunch", amount="150", category="Food", day="2026-11-01"):
    return client.post(
        "/expenses/add",
        data={"title": title, "amount": amount, "category": category, "date": day, "note": ""},
        follow_redirects=True,
    )
