from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from sqlalchemy import func

app = Flask(__name__)
app.config["SECRET_KEY"] = "expense-tracker-secret"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///expenses.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

CATEGORIES = [
    "Food", "Travel", "Shopping",
    "Bills", "Entertainment", "Others"
]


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


def get_budget():
    budget = db.session.get(Budget, 1)
    if budget is None:
        budget = Budget(id=1, amount=Decimal("5000.00"))
        db.session.add(budget)
        db.session.commit()
    return budget.amount


@app.route("/")
def index():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "")
    start_date = request.args.get("start_date", "")
    end_date = request.args.get("end_date", "")

    query = Expense.query

    if search:
        query = query.filter(Expense.title.ilike(f"%{search}%"))

    if category in CATEGORIES:
        query = query.filter_by(category=category)

    if start_date:
        try:
            query = query.filter(
                Expense.expense_date >= date.fromisoformat(start_date)
            )
        except ValueError:
            flash("Invalid start date.", "error")

    if end_date:
        try:
            query = query.filter(
                Expense.expense_date <= date.fromisoformat(end_date)
            )
        except ValueError:
            flash("Invalid end date.", "error")

    expenses = query.order_by(Expense.expense_date.desc()).all()

    total = db.session.query(
        func.coalesce(func.sum(Expense.amount), 0)
    ).scalar()
    total = Decimal(str(total))

    count = Expense.query.count()
    budget = get_budget()
    remaining = budget - total

    category_totals = {}
    for item in Expense.query.all():
        category_totals[item.category] = (
            category_totals.get(item.category, Decimal("0.00"))
            + item.amount
        )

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
        start_date=start_date,
        end_date=end_date
    )


@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form.get("title", "").strip()
    amount_text = request.form.get("amount", "").strip()
    category = request.form.get("category", "")
    date_text = request.form.get("expense_date", "")
    description = request.form.get("description", "").strip()

    if not title:
        flash("Please enter an expense title.", "error")
        return redirect(url_for("index"))

    if category not in CATEGORIES:
        flash("Please select a valid category.", "error")
        return redirect(url_for("index"))

    try:
        amount = Decimal(amount_text)
        if not amount.is_finite() or amount <= 0:
            raise InvalidOperation
        expense_date = date.fromisoformat(date_text)
    except (InvalidOperation, ValueError):
        flash("Enter a valid positive amount and date.", "error")
        return redirect(url_for("index"))

    expense = Expense(
        title=title,
        amount=amount,
        category=category,
        expense_date=expense_date,
        description=description
    )

    db.session.add(expense)
    db.session.commit()
    flash("Expense added successfully!", "success")
    return redirect(url_for("index"))


@app.route("/edit/<int:expense_id>", methods=["GET", "POST"])
def edit_expense(expense_id):
    expense = db.get_or_404(Expense, expense_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        amount_text = request.form.get("amount", "").strip()
        category = request.form.get("category", "")
        date_text = request.form.get("expense_date", "")
        description = request.form.get("description", "").strip()

        if not title or category not in CATEGORIES:
            flash("Enter a title and valid category.", "error")
            return redirect(url_for("edit_expense", expense_id=expense.id))

        try:
            amount = Decimal(amount_text)
            if not amount.is_finite() or amount <= 0:
                raise InvalidOperation
            expense_date = date.fromisoformat(date_text)
        except (InvalidOperation, ValueError):
            flash("Enter a valid positive amount and date.", "error")
            return redirect(url_for("edit_expense", expense_id=expense.id))

        expense.title = title
        expense.amount = amount
        expense.category = category
        expense.expense_date = expense_date
        expense.description = description

        db.session.commit()
        flash("Expense updated successfully!", "success")
        return redirect(url_for("index"))

    return render_template(
        "edit.html", expense=expense, categories=CATEGORIES
    )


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
        amount = Decimal(request.form.get("budget", ""))
        if not amount.is_finite() or amount <= 0:
            raise InvalidOperation
    except InvalidOperation:
        flash("Enter a valid positive budget.", "error")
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
    app.run(debug=True)