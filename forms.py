from datetime import date

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateField,
    FloatField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)

from config import CATEGORIES

from .models import User


class RegisterForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(3, 30)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=8, max=128)])
    confirm = PasswordField(
        "Confirm password", validators=[DataRequired(), EqualTo("password", "Passwords must match.")]
    )
    submit = SubmitField("Create account")

    def validate_username(self, field):
        if User.query.filter_by(username=field.data.strip()).first():
            raise ValidationError("That username is already taken.")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.strip().lower()).first():
            raise ValidationError("An account with that email already exists.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember me")
    submit = SubmitField("Log in")


class ExpenseForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(max=100)])
    amount = FloatField(
        "Amount", validators=[DataRequired(), NumberRange(min=0.01, max=10_000_000)]
    )
    category = SelectField("Category", choices=[(c, c) for c in CATEGORIES])
    date = DateField("Date", default=date.today, validators=[DataRequired()])
    note = TextAreaField("Note (optional)", validators=[Optional(), Length(max=255)])
    submit = SubmitField("Save")


class BudgetForm(FlaskForm):
    monthly_budget = FloatField(
        "Monthly budget", validators=[NumberRange(min=0, max=100_000_000)]
    )
    submit = SubmitField("Set budget")
