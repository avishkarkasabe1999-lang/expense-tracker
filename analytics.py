"""Helper functions for dashboard analytics (Day 9)."""
from datetime import date

from sqlalchemy import func

from .models import Expense


def _shift_month(d, delta):
    idx = d.year * 12 + (d.month - 1) + delta
    return date(idx // 12, idx % 12 + 1, 1)


def total_amount(query):
    """Sum of all expenses in a query."""
    value = query.order_by(None).with_entities(func.coalesce(func.sum(Expense.amount), 0)).scalar()
    return float(value or 0)


def category_totals(query):
    """[(category, total), ...] biggest first."""
    total = func.sum(Expense.amount)
    rows = (
        query.order_by(None)
        .with_entities(Expense.category, total)
        .group_by(Expense.category)
        .order_by(total.desc())
        .all()
    )
    return [(cat, float(amount)) for cat, amount in rows]


def month_total(user_id, month_start=None):
    """Total spent by a user in the month starting at month_start (default: this month)."""
    start = month_start or date.today().replace(day=1)
    end = _shift_month(start, 1)
    q = Expense.query.filter(
        Expense.user_id == user_id, Expense.date >= start, Expense.date < end
    )
    return total_amount(q)


def monthly_totals(user_id, months=12, today=None):
    """Spending per month for the last `months` months (zeros filled in)."""
    today = today or date.today()
    first = _shift_month(today.replace(day=1), -(months - 1))
    rows = (
        Expense.query.filter(Expense.user_id == user_id, Expense.date >= first)
        .with_entities(Expense.date, Expense.amount)
        .all()
    )
    buckets = {}
    for d, amount in rows:
        key = (d.year, d.month)
        buckets[key] = buckets.get(key, 0.0) + amount

    labels, values = [], []
    for i in range(months):
        m = _shift_month(first, i)
        labels.append(m.strftime("%b %Y"))
        values.append(round(buckets.get((m.year, m.month), 0.0), 2))
    return {"labels": labels, "values": values}


def budget_status(budget, spent):
    if not budget or budget <= 0:
        return None
    percent = spent / budget * 100
    return {
        "budget": budget,
        "spent": spent,
        "remaining": budget - spent,
        "percent": min(round(percent, 1), 100),
        "over": spent > budget,
    }
