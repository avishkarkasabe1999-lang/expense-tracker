import csv
import io
from datetime import date, datetime

from flask import (
    Blueprint,
    Response,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError

from config import CATEGORIES

from . import analytics
from .extensions import db
from .forms import BudgetForm, ExpenseForm
from .models import Expense

bp = Blueprint("main", __name__)

SORTS = {
    "date_desc": (Expense.date.desc(), Expense.id.desc()),
    "date_asc": (Expense.date.asc(), Expense.id.asc()),
    "amount_desc": (Expense.amount.desc(),),
    "amount_asc": (Expense.amount.asc(),),
}


def _parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date() if value else None
    except ValueError:
        return None


def _filtered_query(user_id, args):
    q = Expense.query.filter_by(user_id=user_id)
    category = args.get("category")
    if category in CATEGORIES:
        q = q.filter(Expense.category == category)
    start, end = _parse_date(args.get("start")), _parse_date(args.get("end"))
    if start:
        q = q.filter(Expense.date >= start)
    if end:
        q = q.filter(Expense.date <= end)
    return q


def _commit(success_msg):
    try:
        db.session.commit()
        flash(success_msg, "success")
        return True
    except SQLAlchemyError:
        db.session.rollback()
        flash("Database error. Nothing was saved.", "danger")
        return False


@bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))


@bp.route("/dashboard")
@login_required
def dashboard():
    base = _filtered_query(current_user.id, request.args)
    sort_key = request.args.get("sort", "date_desc")
    ordered = base.order_by(*SORTS.get(sort_key, SORTS["date_desc"]))
    page = request.args.get("page", 1, type=int)
    pagination = ordered.paginate(
        page=page, per_page=current_app.config["EXPENSES_PER_PAGE"], error_out=False
    )

    cat_rows = analytics.category_totals(base)
    spent_this_month = analytics.month_total(current_user.id)

    filter_args = {k: v for k, v in request.args.items() if k != "page" and v}
    return render_template(
        "dashboard.html",
        pagination=pagination,
        expenses=pagination.items,
        categories=CATEGORIES,
        filter_args=filter_args,
        sort_key=sort_key,
        total=analytics.total_amount(base),
        month_total=spent_this_month,
        budget=analytics.budget_status(current_user.monthly_budget, spent_this_month),
        monthly_chart=analytics.monthly_totals(current_user.id),
        category_chart={
            "labels": [c for c, _ in cat_rows],
            "values": [round(v, 2) for _, v in cat_rows],
        },
        budget_form=BudgetForm(monthly_budget=current_user.monthly_budget),
    )


@bp.route("/expenses/add", methods=["GET", "POST"])
@login_required
def add_expense():
    form = ExpenseForm()
    if form.validate_on_submit():
        expense = Expense(
            title=form.title.data.strip(),
            amount=form.amount.data,
            category=form.category.data,
            date=form.date.data,
            note=(form.note.data or "").strip() or None,
            user_id=current_user.id,
        )
        db.session.add(expense)
        if _commit("Expense added."):
            return redirect(url_for("main.dashboard"))
    return render_template("expense_form.html", form=form, heading="Add expense")


@bp.route("/expenses/<int:expense_id>/edit", methods=["GET", "POST"])
@login_required
def edit_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    form = ExpenseForm(obj=expense)
    if form.validate_on_submit():
        expense.title = form.title.data.strip()
        expense.amount = form.amount.data
        expense.category = form.category.data
        expense.date = form.date.data
        expense.note = (form.note.data or "").strip() or None
        if _commit("Expense updated."):
            return redirect(url_for("main.dashboard"))
    return render_template("expense_form.html", form=form, heading="Edit expense")


@bp.route("/expenses/<int:expense_id>/delete", methods=["POST"])
@login_required
def delete_expense(expense_id):
    expense = Expense.query.filter_by(id=expense_id, user_id=current_user.id).first_or_404()
    db.session.delete(expense)
    _commit("Expense deleted.")
    return redirect(url_for("main.dashboard"))


@bp.route("/budget", methods=["POST"])
@login_required
def set_budget():
    form = BudgetForm()
    if form.validate_on_submit():
        current_user.monthly_budget = form.monthly_budget.data or 0
        _commit("Monthly budget updated.")
    else:
        flash("Enter a valid budget amount.", "danger")
    return redirect(url_for("main.dashboard"))


@bp.route("/export.csv")
@login_required
def export_csv():
    rows = _filtered_query(current_user.id, request.args).order_by(Expense.date.desc()).all()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Date", "Title", "Category", "Amount", "Note"])
    for e in rows:
        writer.writerow([e.date.isoformat(), e.title, e.category, f"{e.amount:.2f}", e.note or ""])
    filename = f"expenses_{date.today().isoformat()}.csv"
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
