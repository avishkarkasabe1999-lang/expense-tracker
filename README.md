# 💸 Personal Expense Tracker

A full-stack Python web app to record, categorize and analyze personal expenses.
Built with **Flask, SQLAlchemy, Flask-Login, Flask-WTF, Bootstrap 5 and Chart.js**.

## Features
- Sign up, log in and log out securely (hashed passwords, CSRF protection, session handling)
- Add, edit and delete expenses (each user only sees their own data)
- Categories, filter by category / date range, sort by date or amount, pagination
- Dashboard analytics: total, this-month spend, monthly budget progress
- Charts: monthly spending trend (line) and category distribution (pie)
- Export filtered expenses to CSV
- Flash messages, responsive Bootstrap UI, error pages, unit tests
- Deployment ready (gunicorn + Procfile, secrets via `.env`)

## Project structure
```
expense-tracker/
├── app/
│   ├── __init__.py      # app factory
│   ├── extensions.py    # db, login, csrf, migrate
│   ├── models.py        # User, Expense
│   ├── forms.py         # Flask-WTF forms + validation
│   ├── auth.py          # signup / login / logout
│   ├── main.py          # dashboard, CRUD, budget, CSV export
│   ├── analytics.py     # totals, monthly + category helpers
│   ├── templates/       # base, login, register, dashboard, expense_form, error
│   └── static/css/
├── tests/               # pytest unit tests
├── config.py
├── run.py               # entry point (gunicorn run:app)
├── requirements.txt
├── Procfile
├── .env.example
└── .gitignore
```

## Run locally
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then edit SECRET_KEY
python run.py                   # http://127.0.0.1:5000
```
The SQLite database is created automatically on first run (in `instance/`).

## Run tests
```bash
pytest
```

## Database migrations (Flask-Migrate)
Flask-Migrate is wired in for future schema changes:
```bash
flask --app run db init
flask --app run db migrate -m "describe change"
flask --app run db upgrade
```

## Deploy (Render / Railway)
1. Push the repo to GitHub.
2. Create a new **Web Service** from the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn run:app`
5. Environment variables: `SECRET_KEY` (long random string), optional `DATABASE_URL` (PostgreSQL URL; also uncomment `psycopg2-binary` in `requirements.txt`).

Generate a secret key with: `python -c "import secrets; print(secrets.token_hex(32))"`

## Optional upgrades
- Password reset via email
- Recurring expenses
- PostgreSQL in production (already supported via `DATABASE_URL`)
