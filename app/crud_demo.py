
from datetime import date

from sqlalchemy import select

from app import create_app
from app.extensions import db
from app.database import User, TransactionDB, CategoryDB


app = create_app()

with app.app_context():

    username = input("Enter your existing Finance Tracker username: ").strip()

    user = db.session.scalar(
        select(User).where(User.username == username)
    )

    if user is None:
        print("User not found. Please register or enter a valid username.")
    else:

        # Find the Food category
        category = db.session.scalar(
            select(CategoryDB).where(CategoryDB.name == "Food")
        )

        # Create it only if it does not exist
        if category is None:
            category = CategoryDB(name="Food")
            db.session.add(category)
            db.session.flush()

        # CREATE
        transaction = TransactionDB(
            amount=500,
            category=category,
            user_id=user.id,
            description="Day 8 CRUD Demo",
            transaction_date=date.today(),
            type="expense"
        )

        db.session.add(transaction)
        db.session.commit()

        demo_id = transaction.id
        print("CREATE: Transaction added!", demo_id)

        # READ
        result = db.session.scalar(
            select(TransactionDB).where(
                TransactionDB.id == demo_id,
                TransactionDB.user_id == user.id
            )
        )

        print(
            "READ:",
            result.description,
            result.amount,
            result.category.name
        )

        # UPDATE
        result.amount = 600
        db.session.commit()

        print("UPDATE: New amount =", result.amount)

        # DELETE only the demo transaction
        db.session.delete(result)
        db.session.commit()

        print("DELETE: Demo transaction removed!")
