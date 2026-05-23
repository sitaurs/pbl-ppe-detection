"""notification retry state

Revision ID: 0002_notification_retry_state
Revises: 0001_initial_schema
Create Date: 2026-05-21
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_notification_retry_state"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("notifications", sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("notifications", sa.Column("last_attempt_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("notifications", sa.Column("next_attempt_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("notifications", sa.Column("last_error", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("notifications", "last_error")
    op.drop_column("notifications", "next_attempt_at")
    op.drop_column("notifications", "last_attempt_at")
    op.drop_column("notifications", "attempt_count")
