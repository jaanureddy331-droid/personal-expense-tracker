import os
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", "sqlite:///expenses.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

CATEGORIES = [
    "Food", "Travel", "Shopping",
    "Bills", "Entertainment", "Others"
]
DEFAULT_BUDGET = Decimal("5000.00")
MAX_AMOUNT = Decimal("99999999.99")  # Numeric(10, 2) maximum


class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    category = db.Column(db.String(30), nullable=False)
    expense_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.String(250))


class Budget(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Numeric(10, 2), nullable=False)


def parse_positive_money(value):
    """Return a valid positive monetary amount."""
    try:
        amount = Decimal((value or "").strip())

        if not amount.is_finite() or amount <= 0 or amount > MAX_AMOUNT:
            raise ValueError(
                "Amount must be positive and within the supported limit."
            )

        rounded = amount.quantize(Decimal("0.01"))

        if amount != rounded:
            raise ValueError(
                "Amount must have no more than two decimal places."
            )

        return rounded

    except (InvalidOperation, AttributeError):
        raise ValueError("Enter a valid amount.") from None
   


def parse_iso_date(value):
    try:
        return date.fromisoformat((value or "").strip())
    except (ValueError, AttributeError):
        raise ValueError("Enter a valid date.") from None


def month_bounds(reference_date=None):
    """Return [first day of month, first day of next month)."""
    today = reference_date or date.today()
    start = today.replace(day=1)
    if start.month == 12:
        end = date(start.year + 1, 1, 1)
    else:
        end = date(start.year, start.month + 1, 1)
    return start, end


def get_budget():
    budget = db.session.get(Budget, 1)
    if budget is None:
        budget = Budget(id=1, amount=DEFAULT_BUDGET)
        db.session.add(budget)
        db.session.commit()
    return Decimal(str(budget.amount))


@app.route("/")
def index():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "")
    start_date_text = request.args.get("start_date", "").strip()
    end_date_text = request.args.get("end_date", "").strip()

    # Filters affect the history table only, not the monthly budget summary.
    history_query = Expense.query

    if search:
        history_query = history_query.filter(
            Expense.title.ilike(f"%{search}%")
        )

    if category:
        if category in CATEGORIES:
            history_query = history_query.filter_by(category=category)
        else:
            flash("Invalid category filter was ignored.", "error")

    try:
        start_date = parse_iso_date(start_date_text) if start_date_text else None
        end_date = parse_iso_date(end_date_text) if end_date_text else None
        if start_date and end_date and start_date > end_date:
            raise ValueError("The start date cannot be after the end date.")
    except ValueError as error:
        flash(str(error), "error")
        start_date = end_date = None
        start_date_text = end_date_text = ""

    if start_date:
        history_query = history_query.filter(Expense.expense_date >= start_date)
    if end_date:
        history_query = history_query.filter(Expense.expense_date <= end_date)

    expenses = history_query.order_by(
        Expense.expense_date.desc(), Expense.id.desc()
    ).all()

    # Monthly totals use only the current calendar month.
    month_start, next_month_start = month_bounds()
    monthly_query = Expense.query.filter(
        Expense.expense_date >= month_start,
        Expense.expense_date < next_month_start
    )

    total_value = db.session.query(
        func.coalesce(func.sum(Expense.amount), 0)
    ).filter(
        Expense.expense_date >= month_start,
        Expense.expense_date < next_month_start
    ).scalar()
    total = Decimal(str(total_value or 0)).quantize(Decimal("0.01"))
    count = monthly_query.count()

    budget = get_budget()
    remaining = (budget - total).quantize(Decimal("0.01"))

    category_rows = db.session.query(
        Expense.category, func.sum(Expense.amount)
    ).filter(
        Expense.expense_date >= month_start,
        Expense.expense_date < next_month_start
    ).group_by(Expense.category).all()

    category_totals = {
        name: Decimal(str(amount)).quantize(Decimal("0.01"))
        for name, amount in category_rows
    }
    highest_category = (
        max(category_totals, key=category_totals.get)
        if category_totals else "None"
    )

    return render_template(
        "index.html",
        expenses=expenses,
        total=total,
        count=count,
        budget=budget,
        remaining=remaining,
        category_totals=category_totals,
        highest_category=highest_category,
        categories=CATEGORIES,
        search=search,
        selected_category=category,
        start_date=start_date_text,
        end_date=end_date_text,
    )


@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "")
    description = request.form.get("description", "").strip()

    if not title:
        flash("Please enter an expense title.", "error")
        return redirect(url_for("index"))
    if len(title) > 100:
        flash("Expense title must be 100 characters or fewer.", "error")
        return redirect(url_for("index"))
    if category not in CATEGORIES:
        flash("Please select a valid category.", "error")
        return redirect(url_for("index"))
    if len(description) > 250:
        flash("Description must be 250 characters or fewer.", "error")
        return redirect(url_for("index"))

    try:
        amount = parse_positive_money(request.form.get("amount"))
        expense_date = parse_iso_date(request.form.get("expense_date"))


        if expense_date > date.today():
            raise ValueError(
                "Future dates are not allowed. Please select today or an earlier date."
            )

    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("index"))

    db.session.add(Expense(
        title=title,
        amount=amount,
        category=category,
        expense_date=expense_date,
        description=description,
    ))
    db.session.commit()
    flash("Expense added successfully!", "success")
    return redirect(url_for("index"))


@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):
    expense = db.get_or_404(Expense, expense_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "")
        description = request.form.get("description", "").strip()

        if not title or len(title) > 100:
            flash("Enter a title of 1 to 100 characters.", "error")
            return redirect(url_for("edit_expense", expense_id=expense.id))

        if category not in CATEGORIES:
            flash("Please select a valid category.", "error")
            return redirect(url_for("edit_expense", expense_id=expense.id))

        if len(description) > 250:
            flash("Description must be 250 characters or fewer.", "error")
            return redirect(url_for("edit_expense", expense_id=expense.id))

        try:
            amount = parse_positive_money(request.form.get("amount"))
            expense_date = parse_iso_date(request.form.get("expense_date"))

            if expense_date > date.today():
                raise ValueError(
                    "Future dates are not allowed. Please select today or an earlier date."
                )

        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("edit_expense", expense_id=expense.id))

        expense.title = title
        expense.amount = amount
        expense.category = category
        expense.expense_date = expense_date
        expense.description = description

        db.session.commit()
        flash("Expense updated successfully!", "success")
        return redirect(url_for("index"))

    return render_template("edit.html", expense=expense, categories=CATEGORIES)
@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    expense = db.get_or_404(Expense, expense_id)
    db.session.delete(expense)
    db.session.commit()
    flash("Expense deleted successfully!", "success")
    return redirect(url_for("index"))


@app.route("/budget", methods=["POST"])
def update_budget():
    try:
        amount = parse_positive_money(request.form.get("budget"))
    except ValueError as error:
        flash("Enter a valid positive budget. " + str(error), "error")
        return redirect(url_for("index"))

    budget = db.session.get(Budget, 1)
    if budget is None:
        budget = Budget(id=1, amount=amount)
        db.session.add(budget)
    else:
        budget.amount = amount

    db.session.commit()
    flash("Monthly budget updated!", "success")
    return redirect(url_for("index"))


with app.app_context():
    db.create_all()
    get_budget()


if __name__ == "__main__":
    debug_enabled = os.environ.get("FLASK_DEBUG", "").lower() in {"1", "true", "yes"}
    app.run(debug=debug_enabled)
