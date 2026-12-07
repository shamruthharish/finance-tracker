from datetime import date, datetime, timezone
from decimal import Decimal
from flask_login import UserMixin

from sqlalchemy import (
    String,
    Integer,
    Boolean,
    DateTime,
    Date,
    ForeignKey,
    UniqueConstraint,
    Numeric,
    Text,
    Index,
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

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="user",
        server_default="user"
    )

    transactions: Mapped[list["TransactionDB"]] = relationship(
        back_populates="user"
    )

    budgets: Mapped[list["BudgetDB"]] = relationship(
        back_populates="user"
    )

    recurring_transactions: Mapped[list["RecurringTransaction"]] = relationship(
        back_populates="user"
    )

    savings_goals: Mapped[list["SavingsGoal"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan"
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

    recurring_transactions: Mapped[list["RecurringTransaction"]] = relationship(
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
    nullable=False,
    index=True
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=False
    )

    description: Mapped[str] = mapped_column(String(255))

    transaction_date: Mapped[date] = mapped_column(Date)

    type: Mapped[str] = mapped_column(String(20))

    recurring_transaction_id: Mapped[int | None] = mapped_column(
        ForeignKey("recurring_transactions.id", ondelete="SET NULL"),
        nullable=True
    )

    savings_goal_id: Mapped[int | None] = mapped_column(
        ForeignKey("savings_goals.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    savings_goal: Mapped["SavingsGoal | None"] = relationship(
        back_populates="transactions"
    )

    recurring_transaction: Mapped["RecurringTransaction | None"] = relationship(
        back_populates="transactions"
    )

    user: Mapped["User"] = relationship(
        back_populates="transactions"
    )
    # Many transactions belong to one category
    category: Mapped["CategoryDB"] = relationship(
        back_populates="transactions"
    )

    __table_args__ = (
        UniqueConstraint(
            "recurring_transaction_id",
            "transaction_date",
            name="uq_recurring_transaction_date"
        ),
        Index(
            "ix_transactions_user_id_transaction_date",
            "user_id",
            "transaction_date"
        ),
    )


class RecurringTransaction(Base):
    __tablename__ = "recurring_transactions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="CASCADE"), nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    frequency: Mapped[str] = mapped_column(String(20), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    next_run_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    user: Mapped["User"] = relationship(
        back_populates="recurring_transactions"
    )

    category: Mapped["CategoryDB"] = relationship(
        back_populates="recurring_transactions"
    )

    transactions: Mapped[list["TransactionDB"]] = relationship(
        back_populates="recurring_transaction", passive_deletes=True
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
    nullable=False,
    index=True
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

    limit_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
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
# Savings Goal database model
class SavingsGoal(Base):

    __tablename__ = "savings_goals"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    target: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    current: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00")
    )

    deadline: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    user: Mapped["User"] = relationship(
        back_populates="savings_goals"
    )

    transactions: Mapped[list["TransactionDB"]] = relationship(
        back_populates="savings_goal",
        passive_deletes=True
    )
    # Admin Audit Log Model
class AuditLog(Base):

    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    actor_user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    action: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    target_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    target_id: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    details: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    actor: Mapped["User | None"] = relationship(
        foreign_keys=[actor_user_id]
    )