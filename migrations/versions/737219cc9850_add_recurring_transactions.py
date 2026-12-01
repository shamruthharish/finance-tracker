"""add recurring transactions

Revision ID: 737219cc9850
Revises: 46d772aeee7a
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "737219cc9850"
down_revision: Union[str, Sequence[str], None] = "46d772aeee7a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create recurring transaction schedules.
    op.create_table(
        "recurring_transactions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("category_id", sa.Integer(), nullable=False),
        sa.Column("amount", sa.Float(), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=False),
        sa.Column("type", sa.String(length=20), nullable=False),
        sa.Column("frequency", sa.String(length=20), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("next_run_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["category_id"],
            ["categories.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    # SQLite requires batch mode to safely add constraints.
    with op.batch_alter_table(
        "transactions",
        recreate="always",
    ) as batch_op:
        batch_op.add_column(
            sa.Column(
                "recurring_transaction_id",
                sa.Integer(),
                nullable=True,
            )
        )

        batch_op.create_foreign_key(
            "fk_transactions_recurring_transaction_id",
            "recurring_transactions",
            ["recurring_transaction_id"],
            ["id"],
            ondelete="SET NULL",
        )

        batch_op.create_unique_constraint(
            "uq_recurring_transaction_date",
            ["recurring_transaction_id", "transaction_date"],
        )


def downgrade() -> None:
    with op.batch_alter_table(
        "transactions",
        recreate="always",
    ) as batch_op:
        batch_op.drop_constraint(
            "uq_recurring_transaction_date",
            type_="unique",
        )

        batch_op.drop_constraint(
            "fk_transactions_recurring_transaction_id",
            type_="foreignkey",
        )

        batch_op.drop_column("recurring_transaction_id")

    op.drop_table("recurring_transactions")
