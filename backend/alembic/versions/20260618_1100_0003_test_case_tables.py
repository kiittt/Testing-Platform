"""add test case tables

Revision ID: 0003
Revises: 0002
Create Date: 2026-06-18 11:00:00.000000

"""

from collections.abc import Sequence
from typing import Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "test_case",
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("module_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("case_type", sa.String(length=32), nullable=False),
        sa.Column("priority", sa.String(length=16), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("owner_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("tags", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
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
        sa.ForeignKeyConstraint(["module_id"], ["project_module.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["owner_id"], ["user_account.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["project_id"], ["project.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_test_case_module_id"), "test_case", ["module_id"], unique=False)
    op.create_index(op.f("ix_test_case_owner_id"), "test_case", ["owner_id"], unique=False)
    op.create_index(op.f("ix_test_case_priority"), "test_case", ["priority"], unique=False)
    op.create_index(op.f("ix_test_case_project_id"), "test_case", ["project_id"], unique=False)
    op.create_index(op.f("ix_test_case_status"), "test_case", ["status"], unique=False)

    op.create_table(
        "test_case_step",
        sa.Column("case_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("step_order", sa.Integer(), nullable=False),
        sa.Column("step_type", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("config", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("assertion", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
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
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_test_case_step_case_id"), "test_case_step", ["case_id"], unique=False)

    op.create_table(
        "test_case_variable",
        sa.Column("case_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("key", sa.String(length=128), nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("source", sa.String(length=32), nullable=False),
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
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_test_case_variable_case_id"),
        "test_case_variable",
        ["case_id"],
        unique=False,
    )
    op.create_index(
        "ix_test_case_variable_case_id_key_active",
        "test_case_variable",
        ["case_id", "key"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )


def downgrade() -> None:
    op.drop_index(
        "ix_test_case_variable_case_id_key_active",
        table_name="test_case_variable",
    )
    op.drop_index(op.f("ix_test_case_variable_case_id"), table_name="test_case_variable")
    op.drop_table("test_case_variable")
    op.drop_index(op.f("ix_test_case_step_case_id"), table_name="test_case_step")
    op.drop_table("test_case_step")
    op.drop_index(op.f("ix_test_case_status"), table_name="test_case")
    op.drop_index(op.f("ix_test_case_project_id"), table_name="test_case")
    op.drop_index(op.f("ix_test_case_priority"), table_name="test_case")
    op.drop_index(op.f("ix_test_case_owner_id"), table_name="test_case")
    op.drop_index(op.f("ix_test_case_module_id"), table_name="test_case")
    op.drop_table("test_case")
