
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)

from flask_login import login_required, current_user

from app.extensions import db, limiter
from app.database import SavingsGoal


goals_bp = Blueprint("goals", __name__)


@goals_bp.route("/")
@login_required
def list_goals():

    goals = db.session.execute(
        db.select(SavingsGoal)
        .where(SavingsGoal.user_id == current_user.id)
        .order_by(SavingsGoal.deadline.asc())
    ).scalars().all()

    return render_template(
        "goals.html",
        goals=goals
    )


@goals_bp.route("/add", methods=["POST"])
@login_required
@limiter.limit("10 per minute", methods=["POST"])
def add_goal():

    name = request.form.get("name", "").strip()
    target_text = request.form.get("target", "").strip()
    deadline_text = request.form.get("deadline", "").strip()

    if not name or len(name) > 100:
        flash(
            "Goal name must contain between 1 and 100 characters.",
            "error"
        )
        return redirect(url_for("goals.list_goals"))

    try:
        target = Decimal(target_text)

        if not target.is_finite() or target <= 0:
            raise ValueError

    except (InvalidOperation, ValueError):
        flash(
            "Please enter a valid target amount greater than zero.",
            "error"
        )
        return redirect(url_for("goals.list_goals"))

    try:
        deadline = date.fromisoformat(deadline_text)

    except (ValueError, TypeError):
        flash("Please enter a valid deadline.", "error")
        return redirect(url_for("goals.list_goals"))

    goal = SavingsGoal(
        user_id=current_user.id,
        name=name,
        target=target,
        current=Decimal("0.00"),
        deadline=deadline
    )

    try:
        db.session.add(goal)
        db.session.commit()

    except Exception:
        db.session.rollback()
        flash("Could not create your savings goal.", "error")
        return redirect(url_for("goals.list_goals"))

    flash(
        f"Savings goal '{name}' created successfully!",
        "success"
    )

    return redirect(url_for("goals.list_goals"))
