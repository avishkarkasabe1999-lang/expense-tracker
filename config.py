import os

from dotenv import load_dotenv

load_dotenv()

CATEGORIES = [
    "Food",
    "Groceries",
    "Travel",
    "Bills",
    "Entertainment",
    "Shopping",
    "Health",
    "Education",
    "Other",
]


def _database_url():
    url = os.environ.get("DATABASE_URL", "sqlite:///expenses.db")
    # Render/Heroku style URLs start with postgres://, SQLAlchemy needs postgresql://
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CURRENCY_SYMBOL = os.environ.get("CURRENCY_SYMBOL", "₹")
    EXPENSES_PER_PAGE = 10
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
