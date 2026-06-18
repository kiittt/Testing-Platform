"""add test run tables

Revision ID: 0006
Revises: 0005
Create Date: 2026-06-18 17:00:00.000000

"""

from collections.abc import Sequence
from typing import Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0006"
down_revision: Union[str, None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "test_run",
        sa.Column("run_no", sa.String(length=64), nullable=False),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("suite_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("environment_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("trigger_type", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("total_count", sa.Integer(), nullable=False),
        sa.Column("passed_count", sa.Integer(), nullable=False),
        sa.Column("failed_count", sa.Integer(), nullable=False),
        sa.Column("skipped_count", sa.Integer(), nullable=False),
        sa.Column("duration_ms", sa.Integer(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(["created_by"], ["user_account.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["environment_id"], ["environment.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["project.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["suite_id"], ["test_suite.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_test_run_created_at"), "test_run", ["created_at"])
    op.create_index(op.f("ix_test_run_created_by"), "test_run", ["created_by"])
    op.create_index(op.f("ix_test_run_environment_id"), "test_run", ["environment_id"])
    op.create_index(op.f("ix_test_run_project_id"), "test_run", ["project_id"])
    op.create_index(op.f("ix_test_run_run_no"), "test_run", ["run_no"], unique=True)
    op.create_index(op.f("ix_test_run_status"), "test_run", ["status"])
    op.create_index(op.f("ix_test_run_suite_id"), "test_run", ["suite_id"])

    op.create_table(
        "test_run_case",
        sa.Column("run_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("case_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("case_name", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(["case_id"], ["test_case.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["run_id"], ["test_run.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_test_run_case_case_id"), "test_run_case", ["case_id"])
    op.create_index(op.f("ix_test_run_case_run_id"), "test_run_case", ["run_id"])
    op.create_index(op.f("ix_test_run_case_status"), "test_run_case", ["status"])

    op.create_table(
        "test_run_log",
        sa.Column("run_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("level", sa.String(length=16), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("context", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["test_run.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_test_run_log_created_at"), "test_run_log", ["created_at"])
    op.create_index(op.f("ix_test_run_log_level"), "test_run_log", ["level"])
    op.create_index(op.f("ix_test_run_log_run_id"), "test_run_log", ["run_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_test_run_log_run_id"), table_name="test_run_log")
    op.drop_index(op.f("ix_test_run_log_level"), table_name="test_run_log")
    op.drop_index(op.f("ix_test_run_log_created_at"), table_name="test_run_log")
    op.drop_table("test_run_log")
    op.drop_index(op.f("ix_test_run_case_status"), table_name="test_run_case")
    op.drop_index(op.f("ix_test_run_case_run_id"), table_name="test_run_case")
    op.drop_index(op.f("ix_test_run_case_case_id"), table_name="test_run_case")
    op.drop_table("test_run_case")
    op.drop_index(op.f("ix_test_run_suite_id"), table_name="test_run")
    op.drop_index(op.f("ix_test_run_status"), table_name="test_run")
    op.drop_index(op.f("ix_test_run_run_no"), table_name="test_run")
    op.drop_index(op.f("ix_test_run_project_id"), table_name="test_run")
    op.drop_index(op.f("ix_test_run_environment_id"), table_name="test_run")
    op.drop_index(op.f("ix_test_run_created_by"), table_name="test_run")
    op.drop_index(op.f("ix_test_run_created_at"), table_name="test_run")
    op.drop_table("test_run")
