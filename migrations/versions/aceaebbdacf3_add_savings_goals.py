
"""Add savings goals

Revision ID: aceaebbdacf3
Revises: 737219cc9850
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers.
revision: str = 'aceaebbdacf3'
down_revision: Union[str, Sequence[str], None] = '737219cc9850'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # Create the savings goals table.
    op.create_table(
        'savings_goals',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('target', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('current', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('deadline', sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(
            ['user_id'],
            ['users.id'],
            ondelete='CASCADE'
        ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        op.f('ix_savings_goals_user_id'),
        'savings_goals',
        ['user_id'],
        unique=False
    )

    # Safely modify the transactions table for SQLite.
    with op.batch_alter_table('transactions') as batch_op:
        batch_op.add_column(
            sa.Column('savings_goal_id', sa.Integer(), nullable=True)
        )

        batch_op.create_index(
            op.f('ix_transactions_savings_goal_id'),
            ['savings_goal_id'],
            unique=False
        )

        batch_op.create_foreign_key(
            'fk_transactions_savings_goal_id_savings_goals',
            'savings_goals',
            ['savings_goal_id'],
            ['id'],
            ondelete='SET NULL'
        )


def downgrade() -> None:
    """Downgrade schema."""

    with op.batch_alter_table('transactions') as batch_op:
        batch_op.drop_constraint(
            'fk_transactions_savings_goal_id_savings_goals',
            type_='foreignkey'
        )

        batch_op.drop_index(
            op.f('ix_transactions_savings_goal_id')
        )

        batch_op.drop_column('savings_goal_id')

    op.drop_index(
        op.f('ix_savings_goals_user_id'),
        table_name='savings_goals'
    )

    op.drop_table('savings_goals')
