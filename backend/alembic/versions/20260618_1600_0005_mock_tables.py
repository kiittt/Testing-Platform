"""add mock tables

Revision ID: 0005
Revises: 0004
Create Date: 2026-06-18 16:00:00.000000

"""

from collections.abc import Sequence
from typing import Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0005"
down_revision: Union[str, None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "mock_endpoint",
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("environment_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("method", sa.String(length=16), nullable=False),
        sa.Column("path", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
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
        sa.ForeignKeyConstraint(["created_by"], ["user_account.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["environment_id"], ["environment.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["project.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_mock_endpoint_created_by"), "mock_endpoint", ["created_by"])
    op.create_index(op.f("ix_mock_endpoint_environment_id"), "mock_endpoint", ["environment_id"])
    op.create_index(op.f("ix_mock_endpoint_method"), "mock_endpoint", ["method"])
    op.create_index(op.f("ix_mock_endpoint_project_id"), "mock_endpoint", ["project_id"])
    op.create_index(op.f("ix_mock_endpoint_status"), "mock_endpoint", ["status"])
    op.create_index(
        "ix_mock_endpoint_project_env_method_path_active",
        "mock_endpoint",
        ["project_id", "environment_id", "method", "path"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )

    op.create_table(
        "mock_rule",
        sa.Column("endpoint_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("priority", sa.Integer(), nullable=False),
        sa.Column("match_type", sa.String(length=32), nullable=False),
        sa.Column("match_config", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("response_status", sa.Integer(), nullable=False),
        sa.Column("response_headers", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("response_body", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("delay_ms", sa.Integer(), nullable=False),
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
        sa.ForeignKeyConstraint(["endpoint_id"], ["mock_endpoint.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_mock_rule_endpoint_id"), "mock_rule", ["endpoint_id"])
    op.create_index(
        "ix_mock_rule_endpoint_id_name_active",
        "mock_rule",
        ["endpoint_id", "name"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )


def downgrade() -> None:
    op.drop_index("ix_mock_rule_endpoint_id_name_active", table_name="mock_rule")
    op.drop_index(op.f("ix_mock_rule_endpoint_id"), table_name="mock_rule")
    op.drop_table("mock_rule")
    op.drop_index("ix_mock_endpoint_project_env_method_path_active", table_name="mock_endpoint")
    op.drop_index(op.f("ix_mock_endpoint_status"), table_name="mock_endpoint")
    op.drop_index(op.f("ix_mock_endpoint_project_id"), table_name="mock_endpoint")
    op.drop_index(op.f("ix_mock_endpoint_method"), table_name="mock_endpoint")
    op.drop_index(op.f("ix_mock_endpoint_environment_id"), table_name="mock_endpoint")
    op.drop_index(op.f("ix_mock_endpoint_created_by"), table_name="mock_endpoint")
    op.drop_table("mock_endpoint")
