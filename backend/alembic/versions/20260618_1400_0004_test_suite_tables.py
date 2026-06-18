"""add test suite tables

Revision ID: 0004
Revises: 0003
Create Date: 2026-06-18 14:00:00.000000

"""

from collections.abc import Sequence
from typing import Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0004"
down_revision: Union[str, None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "test_suite",
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("suite_type", sa.String(length=32), nullable=False),
        sa.Column("priority", sa.String(length=16), nullable=False),
        sa.Column("owner_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("schedule_enabled", sa.Boolean(), nullable=False),
        sa.Column("cron_expr", sa.String(length=64), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["owner_id"], ["user_account.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["project_id"], ["project.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_test_suite_owner_id"), "test_suite", ["owner_id"], unique=False)
    op.create_index(op.f("ix_test_suite_priority"), "test_suite", ["priority"], unique=False)
    op.create_index(op.f("ix_test_suite_project_id"), "test_suite", ["project_id"], unique=False)
    op.create_index(op.f("ix_test_suite_status"), "test_suite", ["status"], unique=False)
    op.create_index(op.f("ix_test_suite_suite_type"), "test_suite", ["suite_type"], unique=False)

    op.create_table(
        "test_suite_case",
        sa.Column("suite_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("case_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("run_order", sa.Integer(), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["case_id"], ["test_case.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["suite_id"], ["test_suite.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_test_suite_case_case_id"),
        "test_suite_case",
        ["case_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_test_suite_case_suite_id"),
        "test_suite_case",
        ["suite_id"],
        unique=False,
    )
    op.create_index(
        "ix_test_suite_case_suite_id_case_id_active",
        "test_suite_case",
        ["suite_id", "case_id"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )


def downgrade() -> None:
    op.drop_index(
        "ix_test_suite_case_suite_id_case_id_active",
        table_name="test_suite_case",
    )
    op.drop_index(op.f("ix_test_suite_case_suite_id"), table_name="test_suite_case")
    op.drop_index(op.f("ix_test_suite_case_case_id"), table_name="test_suite_case")
    op.drop_table("test_suite_case")
    op.drop_index(op.f("ix_test_suite_suite_type"), table_name="test_suite")
    op.drop_index(op.f("ix_test_suite_status"), table_name="test_suite")
    op.drop_index(op.f("ix_test_suite_project_id"), table_name="test_suite")
    op.drop_index(op.f("ix_test_suite_priority"), table_name="test_suite")
    op.drop_index(op.f("ix_test_suite_owner_id"), table_name="test_suite")
    op.drop_table("test_suite")
