
from functools import wraps
import math
from decimal import Decimal, InvalidOperation
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort,
)

from flask_login import login_required, current_user

from sqlalchemy import func

from app.extensions import db
from app.database import (
    User,
    CategoryDB,
    BudgetDB,
    TransactionDB,
    RecurringTransaction,
    AuditLog,
)
MAX_FINANCIAL_AMOUNT = Decimal("9999999999.99")
admin_bp = Blueprint("admin", __name__)


# --------------------------------------------------
# ADMIN AUTHORIZATION
# --------------------------------------------------

def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped_view(*args, **kwargs):

        if current_user.role != "admin":
            abort(403)

        return view(*args, **kwargs)

    return wrapped_view


# --------------------------------------------------
# AUDIT LOG HELPER
# --------------------------------------------------

def record_audit(action, target_type, target_id=None, details=None):

    log = AuditLog(
        actor_user_id=current_user.id,
        action=action,
        target_type=target_type,
        target_id=target_id,
        details=details,
    )

    db.session.add(log)


# --------------------------------------------------
# ADMIN DASHBOARD
# --------------------------------------------------

@admin_bp.route("/")
@admin_required
def dashboard():

    total_users = db.session.scalar(
        db.select(func.count()).select_from(User)
    )

    total_categories = db.session.scalar(
        db.select(func.count()).select_from(CategoryDB)
    )

    total_budgets = db.session.scalar(
        db.select(func.count()).select_from(BudgetDB)
    )

    total_transactions = db.session.scalar(
        db.select(func.count()).select_from(TransactionDB)
    )

    return render_template(
        "admin/dashboard.html",
        total_users=total_users,
        total_categories=total_categories,
        total_budgets=total_budgets,
        total_transactions=total_transactions,
    )


# --------------------------------------------------
# USER MANAGEMENT
# --------------------------------------------------

@admin_bp.route("/users")
@admin_required
def users():

    all_users = db.session.execute(
        db.select(User).order_by(User.id.desc())
    ).scalars().all()

    return render_template(
        "admin/users.html",
        users=all_users
    )


@admin_bp.route("/users/<int:user_id>/role", methods=["POST"])
@admin_required
def update_user_role(user_id):

    user = db.session.get(User, user_id)

    if user is None:
        abort(404)

    new_role = request.form.get("role", "").strip()

    if new_role not in ("admin", "user"):
        flash("Invalid role selected.", "danger")
        return redirect(url_for("admin.users"))

    if user.id == current_user.id and new_role != "admin":
        flash("You cannot remove your own admin role.", "danger")
        return redirect(url_for("admin.users"))

    old_role = user.role

    if old_role == new_role:
        flash("The user already has this role.", "info")
        return redirect(url_for("admin.users"))

    user.role = new_role

    record_audit(
        action="USER_ROLE_UPDATED",
        target_type="User",
        target_id=user.id,
        details=f"Role changed from {old_role} to {new_role}"
    )

    db.session.commit()

    flash("User role updated successfully.", "success")

    return redirect(url_for("admin.users"))


# --------------------------------------------------
# CATEGORY MANAGEMENT
# --------------------------------------------------

@admin_bp.route("/categories", methods=["GET", "POST"])
@admin_required
def categories():

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        if not name or len(name) > 100:
            flash("Enter a valid category name.", "danger")
            return redirect(url_for("admin.categories"))

        existing = db.session.execute(
            db.select(CategoryDB).where(
                func.lower(CategoryDB.name) == name.lower()
            )
        ).scalar_one_or_none()

        if existing:
            flash("Category already exists.", "danger")
            return redirect(url_for("admin.categories"))

        category = CategoryDB(name=name)

        db.session.add(category)
        db.session.flush()

        record_audit(
            action="CATEGORY_CREATED",
            target_type="Category",
            target_id=category.id,
            details=f"Created category: {name}"
        )

        db.session.commit()

        flash("Category created successfully.", "success")

        return redirect(url_for("admin.categories"))

    all_categories = db.session.execute(
        db.select(CategoryDB).order_by(CategoryDB.name)
    ).scalars().all()

    return render_template(
        "admin/categories.html",
        categories=all_categories
    )


@admin_bp.route("/categories/<int:category_id>/delete", methods=["POST"])
@admin_required
def delete_category(category_id):

    category = db.session.get(CategoryDB, category_id)

    if category is None:
        abort(404)

    # Never delete a category that is being used.
    transaction_count = db.session.scalar(
        db.select(func.count())
        .select_from(TransactionDB)
        .where(TransactionDB.category_id == category.id)
    )

    budget_count = db.session.scalar(
        db.select(func.count())
        .select_from(BudgetDB)
        .where(BudgetDB.category_id == category.id)
    )

    recurring_count = db.session.scalar(
        db.select(func.count())
        .select_from(RecurringTransaction)
        .where(RecurringTransaction.category_id == category.id)
    )

    if transaction_count or budget_count or recurring_count:
        flash(
            "Cannot delete a category that is in use.",
            "danger"
        )
        return redirect(url_for("admin.categories"))

    category_name = category.name
    category_id = category.id

    record_audit(
        action="CATEGORY_DELETED",
        target_type="Category",
        target_id=category_id,
        details=f"Deleted category: {category_name}"
    )

    db.session.delete(category)
    db.session.commit()

    flash("Category deleted successfully.", "success")

    return redirect(url_for("admin.categories"))


# --------------------------------------------------
# BUDGET MANAGEMENT
# --------------------------------------------------

@admin_bp.route("/budgets")
@admin_required
def budgets():

    all_budgets = db.session.execute(
        db.select(BudgetDB).order_by(
            BudgetDB.year.desc(),
            BudgetDB.month.desc(),
            BudgetDB.id.desc()
        )
    ).scalars().all()

    return render_template(
        "admin/budgets.html",
        budgets=all_budgets
    )


@admin_bp.route(
    "/budgets/<int:budget_id>/reset",
    methods=["POST"]
)
@admin_required
def reset_budget(budget_id):

    budget = db.session.get(BudgetDB, budget_id)

    if budget is None:
        abort(404)

    amount_text = request.form.get("limit_amount", "").strip()

    try:
        new_amount = Decimal(amount_text)

        if not new_amount.is_finite() or new_amount <= 0:
            raise ValueError("Invalid budget amount.")

        new_amount = new_amount.quantize(Decimal("0.01"))
        if new_amount > MAX_FINANCIAL_AMOUNT:
            raise ValueError("Amount exceeds the maximum allowed value.")

    except (InvalidOperation, ValueError, TypeError):
        new_amount = Decimal("0.00")

    if new_amount <= 0:
        flash("Enter a valid budget amount greater than zero.", "danger")
        return redirect(url_for("admin.budgets"))

    old_amount = budget.limit_amount
    budget.limit_amount = new_amount

    record_audit(
        action="BUDGET_RESET",
        target_type="Budget",
        target_id=budget.id,
        details=(
            f"User ID: {budget.user_id}; "
            f"Previous limit: {old_amount}; "
            f"New limit: {new_amount}"
        )
    )

    db.session.commit()

    flash("User budget updated successfully.", "success")

    return redirect(url_for("admin.budgets"))


# --------------------------------------------------
# AUDIT LOGS
# --------------------------------------------------

@admin_bp.route("/audit-logs")
@admin_required
def audit_logs():

    logs = db.session.execute(
        db.select(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(200)
    ).scalars().all()

    return render_template(
        "admin/audit_logs.html",
        logs=logs
    )
