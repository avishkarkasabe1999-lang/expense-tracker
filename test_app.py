from datetime import date

from app.analytics import category_totals, monthly_totals, total_amount
from app.extensions import db
from app.models import Expense, User

from conftest import add_expense, login, register


def test_register_and_login(client):
    assert b"Account created" in register(client).data
    assert b"Dashboard" in login(client).data


def test_password_is_hashed(client, app):
    register(client)
    with app.app_context():
        user = User.query.filter_by(username="alice").first()
        assert user.password_hash != "password123"
        assert user.check_password("password123")


def test_duplicate_email_rejected(client):
    register(client)
    resp = register(client, username="alice2")
    assert b"already exists" in resp.data


def test_wrong_password(client):
    register(client)
    assert b"Invalid email or password" in login(client, password="nope-nope")


def test_dashboard_requires_login(client):
    resp = client.get("/dashboard")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_add_edit_delete_expense(client, app):
    register(client)
    login(client)
    assert b"Expense added" in add_expense(client).data

    with app.app_context():
        exp = Expense.query.first()
        exp_id = exp.id
        assert exp.amount == 150

    resp = client.post(
        f"/expenses/{exp_id}/edit",
        data={"title": "Dinner", "amount": "200", "category": "Food", "date": "2026-11-02", "note": ""},
        follow_redirects=True,
    )
    assert b"Expense updated" in resp.data

    resp = client.post(f"/expenses/{exp_id}/delete", follow_redirects=True)
    assert b"Expense deleted" in resp.data
    with app.app_context():
        assert Expense.query.count() == 0


def test_invalid_amount_rejected(client, app):
    register(client)
    login(client)
    add_expense(client, amount="-5")
    with app.app_context():
        assert Expense.query.count() == 0


def test_user_cannot_touch_other_users_expense(client, app):
    register(client)
    login(client)
    add_expense(client)
    client.post("/logout")

    register(client, username="bob", email="bob@example.com")
    login(client, email="bob@example.com")
    with app.app_context():
        exp_id = Expense.query.first().id
    assert client.post(f"/expenses/{exp_id}/delete").status_code == 404
    assert client.get(f"/expenses/{exp_id}/edit").status_code == 404


def test_category_filter_and_csv_export(client):
    register(client)
    login(client)
    add_expense(client, title="Bus", category="Travel", amount="50")
    add_expense(client, title="Pizza", category="Food", amount="300")
    page = client.get("/dashboard?category=Travel").data
    assert b"Bus" in page and b"Pizza" not in page
    csv_resp = client.get("/export.csv")
    assert csv_resp.mimetype == "text/csv"
    assert b"Pizza" in csv_resp.data


def test_analytics(client, app):
    register(client)
    login(client)
    today = date.today().isoformat()
    add_expense(client, amount="100", category="Food", day=today)
    add_expense(client, amount="50", category="Travel", day=today)
    with app.app_context():
        user = User.query.first()
        q = Expense.query.filter_by(user_id=user.id)
        assert total_amount(q) == 150
        assert category_totals(q)[0] == ("Food", 100.0)
        assert monthly_totals(user.id)["values"][-1] == 150.0
