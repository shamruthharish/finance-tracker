
from calendar import monthrange
from datetime import date, timedelta


def calculate_next_run_date(current_date, frequency, anchor_day=None):
    """
    Calculate the next scheduled date.

    For monthly schedules, anchor_day preserves the original
    day of the month to prevent date drift.
    """

    if frequency == "daily":
        return current_date + timedelta(days=1)

    if frequency == "weekly":
        return current_date + timedelta(days=7)

    if frequency == "monthly":
        if anchor_day is None:
            anchor_day = current_date.day

        if current_date.month == 12:
            next_year = current_date.year + 1
            next_month = 1
        else:
            next_year = current_date.year
            next_month = current_date.month + 1

        last_day = monthrange(next_year, next_month)[1]
        next_day = min(anchor_day, last_day)

        return date(next_year, next_month, next_day)

    raise ValueError(
        "Frequency must be daily, weekly, or monthly."
    )

from app.database import RecurringTransaction, TransactionDB
from app.extensions import db


def process_due_recurring_transactions(today=None):
    """
    Create transactions for all recurring schedules that are due.

    This function must run inside a Flask application context.
    """

    if today is None:
        today = date.today()

    schedules = db.session.execute(
    db.select(RecurringTransaction).where(
        RecurringTransaction.is_active.is_(True)
    )
    ).scalars().all()

    created_count = 0

    try:
        for schedule in schedules:

            anchor_day = schedule.start_date.day

            while schedule.next_run_date <= today:

                due_date = schedule.next_run_date

                # Stop if the schedule has passed its end date.
                if schedule.end_date and due_date > schedule.end_date:
                    schedule.is_active = False
                    break

                # Check whether this scheduled transaction already exists.
                existing = db.session.execute(
                    db.select(TransactionDB).where(
                        TransactionDB.recurring_transaction_id == schedule.id,
                        TransactionDB.transaction_date == due_date
                        )
                        ).scalar_one_or_none()

                if existing is None:
                    transaction = TransactionDB(
                        user_id=schedule.user_id,
                        amount=schedule.amount,
                        category_id=schedule.category_id,
                        description=schedule.description,
                        transaction_date=due_date,
                        type=schedule.type,
                        recurring_transaction_id=schedule.id
                    )

                    db.session.add(transaction)
                    created_count += 1

                # Calculate the next scheduled date.
                schedule.next_run_date = calculate_next_run_date(
                    due_date,
                    schedule.frequency,
                    anchor_day
                )

                # Deactivate if the next date is beyond the end date.
                if (
                    schedule.end_date
                    and schedule.next_run_date > schedule.end_date
                ):
                    schedule.is_active = False
                    break

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return created_count
