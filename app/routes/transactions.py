
from datetime import date
from decimal import Decimal, InvalidOperation
import math

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    abort,
    current_app,
    flash,
)

from flask_login import login_required, current_user
from sqlalchemy import or_, func

from app.extensions import db, limiter

from app.database import (
    TransactionDB,
    CategoryDB,
    RecurringTransaction,
    SavingsGoal,
)
MAX_FINANCIAL_AMOUNT = Decimal("9999999999.99")

transactions_bp = Blueprint("transactions", __name__)


def recalculate_savings_goal(goal_id):
    """Recalculate a savings goal using its linked income transactions."""

    goal = db.session.get(SavingsGoal, goal_id)

    if goal is None:
        return None

    total = db.session.scalar(
        db.select(
            func.coalesce(func.sum(TransactionDB.amount), 0)
        ).where(
            TransactionDB.savings_goal_id == goal_id,
            TransactionDB.user_id == goal.user_id,
            TransactionDB.type == "income"
        )
    )

    goal.current = Decimal(str(total)).quantize(Decimal("0.01"))

    return goal


@transactions_bp.route("/")
@login_required
def list_transactions():

    search = request.args.get("search", "").strip()
    category_id = request.args.get("category", "").strip()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    query = db.select(TransactionDB).where(
        TransactionDB.user_id == current_user.id
    )

    if search:
        query = query.where(
            TransactionDB.description.ilike(f"%{search}%")
        )

    if category_id:
        try:
            category_id = int(category_id)
            query = query.where(
                TransactionDB.category_id == category_id
            )
        except ValueError:
            category_id = ""

    if start_date:
        try:
            start_date = date.fromisoformat(start_date)
            query = query.where(
                TransactionDB.transaction_date >= start_date
            )
        except ValueError:
            start_date = ""

    if end_date:
        try:
            end_date = date.fromisoformat(end_date)
            query = query.where(
                TransactionDB.transaction_date <= end_date
            )
        except ValueError:
            end_date = ""

    query = query.order_by(
        TransactionDB.transaction_date.desc()
    )

    page = request.args.get("page", 1, type=int)

    pagination = db.paginate(
        query,
        page=page,
        per_page=10,
        error_out=False
    )

    categories = db.session.scalars(
        db.select(CategoryDB)
        .join(TransactionDB)
        .where(TransactionDB.user_id == current_user.id)
        .distinct()
        .order_by(CategoryDB.name)
    ).all()

    return render_template(
        "transactions.html",
        transactions=pagination.items,
        pagination=pagination,
        categories=categories,
        search=search,
        selected_category=category_id,
        start_date=(
            start_date.isoformat()
            if isinstance(start_date, date)
            else start_date
        ),
        end_date=(
            end_date.isoformat()
            if isinstance(end_date, date)
            else end_date
        )
    )


@transactions_bp.route("/add", methods=["GET", "POST"])
@login_required
@limiter.limit("10 per minute", methods=["POST"])
def add_transaction():

    categories = db.session.execute(
        db.select(CategoryDB).order_by(CategoryDB.name)
    ).scalars().all()

    goals = db.session.execute(
        db.select(SavingsGoal)
        .where(SavingsGoal.user_id == current_user.id)
        .order_by(SavingsGoal.name)
    ).scalars().all()

    if request.method == "POST":

        amount_text = request.form.get("amount", "").strip()
        category_text = request.form.get("category_id", "").strip()
        description = request.form.get("description", "").strip()
        date_text = request.form.get("transaction_date", "").strip()
        transaction_type = request.form.get("type", "").strip().lower()

        is_recurring = request.form.get("is_recurring") == "on"
        frequency = request.form.get("frequency", "").strip().lower()
        end_date_text = request.form.get("end_date", "").strip()

        savings_goal_text = request.form.get(
            "savings_goal_id", ""
        ).strip()

        savings_goal = None
        error = None

        # Validate amount
        try:
            amount = Decimal(amount_text)

            if not amount.is_finite() or amount <= 0:
                error = "Amount must be a valid number greater than zero."
            else:
                amount = amount.quantize(Decimal("0.01"))

                if amount > MAX_FINANCIAL_AMOUNT:
                    error = "Amount exceeds the maximum allowed value."
        except (InvalidOperation, ValueError, TypeError):
            error = "Please enter a valid amount."

        # Validate category
        category = None

        if not error:
            try:
                category_id = int(category_text)
                category = db.session.get(CategoryDB, category_id)

                if category is None:
                    error = "Please select a valid category."

            except (ValueError, TypeError):
                error = "Please select a valid category."

        # Validate description
        if not error and (
            not description or len(description) > 255
        ):
            error = "Description must contain 1–255 characters."

        # Validate date
        transaction_date = None

        if not error:
            try:
                transaction_date = date.fromisoformat(date_text)
            except (ValueError, TypeError):
                error = "Please enter a valid date."

        # Validate transaction type
        if not error and transaction_type not in ("income", "expense"):
            error = "Please select income or expense."

        # Validate savings goal
        if not error and savings_goal_text:
            try:
                savings_goal_id = int(savings_goal_text)

                savings_goal = db.session.execute(
                    db.select(SavingsGoal).where(
                        SavingsGoal.id == savings_goal_id,
                        SavingsGoal.user_id == current_user.id
                    )
                ).scalar_one_or_none()

                if savings_goal is None:
                    error = "Please select a valid savings goal."

                elif transaction_type != "income":
                    error = (
                        "Only income transactions can contribute "
                        "to savings goals."
                    )

                elif is_recurring:
                    error = (
                        "Savings goal contributions must be "
                        "normal transactions."
                    )

            except ValueError:
                error = "Please select a valid savings goal."

        # Validate recurring schedule
        end_date = None

        if not error and is_recurring:

            if frequency not in ("daily", "weekly", "monthly"):
                error = "Please select a valid recurring frequency."

            elif end_date_text:
                try:
                    end_date = date.fromisoformat(end_date_text)

                    if end_date < transaction_date:
                        error = "End date cannot be before the start date."

                except ValueError:
                    error = "Please enter a valid end date."

        if error:
            return render_template(
                "add_transaction.html",
                categories=categories,
                goals=goals,
                error=error,
                form_data=request.form
            )

        goal_reached_name = None

        try:

            if is_recurring:

                schedule = RecurringTransaction(
                    user_id=current_user.id,
                    category_id=category.id,
                    amount=amount,
                    description=description,
                    type=transaction_type,
                    frequency=frequency,
                    start_date=transaction_date,
                    next_run_date=transaction_date,
                    end_date=end_date,
                    is_active=True
                )

                db.session.add(schedule)
                db.session.flush()

                if transaction_date <= date.today():

                    first_transaction = TransactionDB(
                        user_id=current_user.id,
                        amount=amount,
                        category_id=category.id,
                        description=description,
                        transaction_date=transaction_date,
                        type=transaction_type,
                        recurring_transaction_id=schedule.id
                    )

                    db.session.add(first_transaction)

                    from app.tasks.recurring import calculate_next_run_date

                    schedule.next_run_date = calculate_next_run_date(
                        transaction_date,
                        frequency,
                        transaction_date.day
                    )

                    if end_date and schedule.next_run_date > end_date:
                        schedule.is_active = False

            else:

                transaction = TransactionDB(
                    user_id=current_user.id,
                    amount=amount,
                    category_id=category.id,
                    description=description,
                    transaction_date=transaction_date,
                    type=transaction_type,
                    savings_goal_id=(
                        savings_goal.id if savings_goal else None
                    )
                )

                db.session.add(transaction)
                db.session.flush()

                if savings_goal:

                    old_current = savings_goal.current

                    updated_goal = recalculate_savings_goal(
                        savings_goal.id
                    )

                    if (
                        old_current < updated_goal.target
                        and updated_goal.current >= updated_goal.target
                    ):
                        goal_reached_name = updated_goal.name

            db.session.commit()

        except Exception:

            current_app.logger.exception(
                "Failed to save transaction or recurring schedule."
            )

            db.session.rollback()

            return render_template(
                "add_transaction.html",
                categories=categories,
                goals=goals,
                error="Could not save the transaction. Please try again.",
                form_data=request.form
            )

        if goal_reached_name:
            flash(
                f"Congratulations! You reached your "
                f"'{goal_reached_name}' savings goal!",
                "success"
            )

        return redirect(url_for("transactions.list_transactions"))

    return render_template(
        "add_transaction.html",
        categories=categories,
        goals=goals,
        error=None,
        form_data={}
    )


@transactions_bp.route("/edit/<int:transaction_id>", methods=["GET", "POST"])
@limiter.limit("10 per minute", methods=["POST"])
@login_required
def edit_transaction(transaction_id):

    transaction = db.session.execute(
        db.select(TransactionDB).where(
            TransactionDB.id == transaction_id,
            TransactionDB.user_id == current_user.id
        )
    ).scalar_one_or_none()

    if transaction is None:
        abort(404)

    categories = db.session.execute(
        db.select(CategoryDB).order_by(CategoryDB.name)
    ).scalars().all()

    goals = db.session.execute(
        db.select(SavingsGoal)
        .where(SavingsGoal.user_id == current_user.id)
        .order_by(SavingsGoal.name)
    ).scalars().all()

    if request.method == "POST":

        amount_text = request.form.get("amount", "").strip()
        category_text = request.form.get("category_id", "").strip()
        description = request.form.get("description", "").strip()
        date_text = request.form.get("transaction_date", "").strip()
        transaction_type = request.form.get("type", "").strip().lower()

        savings_goal_text = request.form.get(
            "savings_goal_id", ""
        ).strip()

        savings_goal = None
        error = None

        # Validate amount
        try:
            amount = Decimal(amount_text)

            if not amount.is_finite() or amount <= 0:
                error = "Enter an amount greater than zero."
            else:
                amount = amount.quantize(Decimal("0.01"))

        except (InvalidOperation, ValueError, TypeError):
            error = "Enter a valid amount."

        # Validate category
        category = None

        if not error:
            try:
                category = db.session.get(
                    CategoryDB, int(category_text)
                )

                if category is None:
                    error = "Select a valid category."

            except (ValueError, TypeError):
                error = "Select a valid category."

        # Validate description
        if not error and (
            not description or len(description) > 255
        ):
            error = "Description must contain 1–255 characters."

        # Validate date
        transaction_date = None

        if not error:
            try:
                transaction_date = date.fromisoformat(date_text)
            except (ValueError, TypeError):
                error = "Enter a valid date."

        # Validate transaction type
        if not error and transaction_type not in ("income", "expense"):
            error = "Select income or expense."

        # Validate savings goal
        if not error and savings_goal_text:
            try:
                savings_goal_id = int(savings_goal_text)

                savings_goal = db.session.execute(
                    db.select(SavingsGoal).where(
                        SavingsGoal.id == savings_goal_id,
                        SavingsGoal.user_id == current_user.id
                    )
                ).scalar_one_or_none()

                if savings_goal is None:
                    error = "Please select a valid savings goal."

                elif transaction_type != "income":
                    error = (
                        "Only income transactions can contribute "
                        "to savings goals."
                    )

            except ValueError:
                error = "Please select a valid savings goal."

        if error:
            return render_template(
                "edit_transaction.html",
                transaction=transaction,
                categories=categories,
                goals=goals,
                error=error,
                form_data=request.form
            )

        # Remember previous goal balances before editing
        old_goal_id = transaction.savings_goal_id
        new_goal_id = savings_goal.id if savings_goal else None

        affected_goal_ids = {
            goal_id
            for goal_id in (old_goal_id, new_goal_id)
            if goal_id is not None
        }

        previous_balances = {}

        for goal_id in affected_goal_ids:
            goal = db.session.get(SavingsGoal, goal_id)

            if goal:
                previous_balances[goal_id] = goal.current

        # Update transaction
        transaction.amount = amount
        transaction.category_id = category.id
        transaction.description = description
        transaction.transaction_date = transaction_date
        transaction.type = transaction_type
        transaction.savings_goal_id = new_goal_id

        reached_goal_names = []

        try:

            db.session.flush()

            # Recalculate every affected goal
            for goal_id in affected_goal_ids:

                updated_goal = recalculate_savings_goal(goal_id)

                if updated_goal is None:
                    continue

                previous_amount = previous_balances.get(
                    goal_id,
                    Decimal("0.00")
                )

                if (
                    previous_amount < updated_goal.target
                    and updated_goal.current >= updated_goal.target
                ):
                    reached_goal_names.append(updated_goal.name)

            db.session.commit()

        except Exception:

            current_app.logger.exception(
                "Failed to update transaction."
            )

            db.session.rollback()

            return render_template(
                "edit_transaction.html",
                transaction=transaction,
                categories=categories,
                goals=goals,
                error="Could not update transaction.",
                form_data=request.form
            )

        for goal_name in reached_goal_names:
            flash(
                f"Congratulations! You reached your "
                f"'{goal_name}' savings goal!",
                "success"
            )

        return redirect(url_for("transactions.list_transactions"))

    return render_template(
        "edit_transaction.html",
        transaction=transaction,
        categories=categories,
        goals=goals,
        error=None,
        form_data={
            "amount": str(transaction.amount),
            "category_id": str(transaction.category_id),
            "description": transaction.description,
            "transaction_date": transaction.transaction_date.isoformat(),
            "type": transaction.type,
            "savings_goal_id": (
                str(transaction.savings_goal_id)
                if transaction.savings_goal_id else ""
            )
        }
    )


@transactions_bp.route("/delete/<int:transaction_id>", methods=["POST"])
@limiter.limit("10 per minute", methods=["POST"])
@login_required
def delete_transaction(transaction_id):

    transaction = db.session.execute(
        db.select(TransactionDB).where(
            TransactionDB.id == transaction_id,
            TransactionDB.user_id == current_user.id
        )
    ).scalar_one_or_none()

    if transaction is None:
        abort(404)

    goal_id = transaction.savings_goal_id

    try:

        db.session.delete(transaction)
        db.session.flush()

        if goal_id:
            recalculate_savings_goal(goal_id)

        db.session.commit()

    except Exception:

        db.session.rollback()
        current_app.logger.exception(
            "Failed to delete transaction."
        )
        abort(500)

    return redirect(url_for("transactions.list_transactions"))
