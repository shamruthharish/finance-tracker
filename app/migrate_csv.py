
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from sqlalchemy import select

from app import create_app
from app.extensions import db
from app.database import User, TransactionDB, CategoryDB
MAX_FINANCIAL_AMOUNT = Decimal("9999999999.99")

def migrate_csv(csv_path, username):
    app = create_app()

    with app.app_context():

        user = db.session.scalar(
            select(User).where(User.username == username)
        )

        if user is None:
            print("User not found. Please enter a valid username.")
            return

        imported = 0
        duplicates = 0
        skipped = 0

        # Load existing categories
        categories = {
            category.name: category
            for category in db.session.scalars(
                select(CategoryDB)
            ).all()
        }

        # Check existing transactions belonging to this user
        existing_records = {
            (
                Decimal(str(item.amount)).quantize(Decimal("0.01")),
                item.category.name,
                item.description,
                item.transaction_date,
                item.type
            )
            for item in db.session.scalars(
                select(TransactionDB).where(
                    TransactionDB.user_id == user.id
                )
            ).all()
        }

        with open(csv_path, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                try:
                    amount = Decimal(row["amount"].strip())

                    if not amount.is_finite() or amount <= 0:
                           raise ValueError("Invalid transaction amount")
                    amount = amount.quantize(Decimal("0.01"))
                    if amount > MAX_FINANCIAL_AMOUNT:
                        raise ValueError("Invalid transaction amount")
                    category_name = row["category"].strip()
                    description = row["description"].strip()
                    transaction_date = date.fromisoformat(row["date"])
                    transaction_type = row["type"].strip()

                    if (
                        not category_name
                        or not description
                        or transaction_type not in ("income", "expense")
                    ):
                        raise ValueError("Invalid transaction")

                    record = (
                        amount,
                        category_name,
                        description,
                        transaction_date,
                        transaction_type
                    )

                    if record in existing_records:
                        duplicates += 1
                        continue

                    category = categories.get(category_name)

                    if category is None:
                        category = CategoryDB(name=category_name)
                        db.session.add(category)
                        db.session.flush()
                        categories[category_name] = category

                    transaction = TransactionDB(
                        amount=amount,
                        category=category,
                        user_id=user.id,
                        description=description,
                        transaction_date=transaction_date,
                        type=transaction_type
                    )

                    db.session.add(transaction)
                    existing_records.add(record)
                    imported += 1

                except (
                    InvalidOperation,
                    ValueError,
                    TypeError,
                    KeyError,
                    AttributeError,
                ):
                    skipped += 1

        db.session.commit()

        print("CSV Migration Completed!")
        print("Imported:", imported)
        print("Duplicates:", duplicates)
        print("Skipped:", skipped)


if __name__ == "__main__":
    username = input("Enter the Finance Tracker username: ").strip()
    migrate_csv("transactions_import.csv", username)
