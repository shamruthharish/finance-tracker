from datetime import date

from flask_login import UserMixin

from sqlalchemy import (
    String,
    Integer,
    Float,
    Date,
    ForeignKey,
    UniqueConstraint,
    Numeric,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)

# Base class
class Base(DeclarativeBase):
    pass


class User(UserMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    username: Mapped[str] = mapped_column(
        String(80), unique=True, nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(120), unique=True, nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False
    )
    transactions: Mapped[list["TransactionDB"]] = relationship(
        back_populates="user"
    )

    budgets: Mapped[list["BudgetDB"]] = relationship(
        back_populates="user"
    )



# Category database model
class CategoryDB(Base):

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    # One category can have many transactions
    transactions: Mapped[list["TransactionDB"]] = relationship(
    back_populates="category",
    cascade="all, delete-orphan",
    passive_deletes=True
)
    budgets: Mapped[list["BudgetDB"]] = relationship(
    back_populates="category",
    cascade="all, delete-orphan",
    passive_deletes=True
)


# Transaction database model
class TransactionDB(Base):

    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    amount: Mapped[float] = mapped_column(Float)

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=False
    )

    description: Mapped[str] = mapped_column(String(255))

    transaction_date: Mapped[date] = mapped_column(Date)

    type: Mapped[str] = mapped_column(String(20))
    user: Mapped["User"] = relationship(
        back_populates="transactions"
    )
    # Many transactions belong to one category
    category: Mapped["CategoryDB"] = relationship(
        back_populates="transactions"
    )
# Budget database model
class BudgetDB(Base):

    __tablename__ = "budgets"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    category_id: Mapped[int] = mapped_column(
    ForeignKey("categories.id", ondelete="CASCADE"),
    nullable=False
)

    month: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    year: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    limit_amount: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )
    user: Mapped["User"] = relationship(
        back_populates="budgets"
    )

    category: Mapped["CategoryDB"] = relationship(
        back_populates="budgets"
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "category_id",
            "month",
            "year",
            name="unique_user_category_month_budget"
        ),
    )
