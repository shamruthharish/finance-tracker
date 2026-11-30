
from sqlalchemy import select

from app import create_app
from app.extensions import db
from app.database import User, CategoryDB, BudgetDB


def seed_data(username):
    app = create_app()

    with app.app_context():

        user = db.session.scalar(
            select(User).where(User.username == username)
        )

        if user is None:
            print("User not found. Please enter a valid username.")
            return

        try:
            # Sample categories
            category_names = [
                "Food",
                "Travel",
                "Shopping",
                "Entertainment",
            ]

            for name in category_names:
                category = db.session.scalar(
                    select(CategoryDB).where(CategoryDB.name == name)
                )

                if category is None:
                    db.session.add(CategoryDB(name=name))

            db.session.flush()

            # Sample monthly budgets
            sample_budgets = {
                "Food": 1000,
                "Travel": 2000,
                "Shopping": 1500,
                "Entertainment": 800,
            }

            for name, limit in sample_budgets.items():
                category = db.session.scalar(
                    select(CategoryDB).where(CategoryDB.name == name)
                )

                existing_budget = db.session.scalar(
                    select(BudgetDB).where(
                        BudgetDB.category_id == category.id,
                        BudgetDB.user_id == user.id,
                        BudgetDB.month == 11,
                        BudgetDB.year == 2026,
                    )
                )

                if existing_budget is None:
                    db.session.add(
                        BudgetDB(
                            category_id=category.id,
                            user_id=user.id,
                            month=11,
                            year=2026,
                            limit_amount=limit,
                        )
                    )

            db.session.commit()
            print("Seed data inserted successfully!")

        except Exception:
            db.session.rollback()
            raise


if __name__ == "__main__":
    username = input("Enter the Finance Tracker username: ").strip()
    seed_data(username)
