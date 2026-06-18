"""add test run step table

Revision ID: 0007
Revises: 0006
Create Date: 2026-06-18 19:00:00.000000

"""

from collections.abc import Sequence
from typing import Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0007"
down_revision: Union[str, None] = "0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "test_run_step",
        sa.Column("run_case_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("step_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("step_name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("request_snapshot", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("response_snapshot", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(["run_case_id"], ["test_run_case.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["step_id"], ["test_case_step.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_test_run_step_created_at"), "test_run_step", ["created_at"])
    op.create_index(op.f("ix_test_run_step_run_case_id"), "test_run_step", ["run_case_id"])
    op.create_index(op.f("ix_test_run_step_status"), "test_run_step", ["status"])
    op.create_index(op.f("ix_test_run_step_step_id"), "test_run_step", ["step_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_test_run_step_step_id"), table_name="test_run_step")
    op.drop_index(op.f("ix_test_run_step_status"), table_name="test_run_step")
    op.drop_index(op.f("ix_test_run_step_run_case_id"), table_name="test_run_step")
    op.drop_index(op.f("ix_test_run_step_created_at"), table_name="test_run_step")
    op.drop_table("test_run_step")
