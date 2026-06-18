from typing import Optional
from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Environment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "environment"
    __table_args__ = (
        Index(
            "ix_environment_project_id_code_active",
            "project_id",
            "code",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
            sqlite_where=text("deleted_at IS NULL"),
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    base_url: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)

    project: Mapped["Project"] = relationship(back_populates="environments")
    variables: Mapped[list["EnvironmentVariable"]] = relationship(
        back_populates="environment",
        cascade="all, delete-orphan",
    )
    mock_endpoints: Mapped[list["MockEndpoint"]] = relationship(
        back_populates="environment",
        cascade="all, delete-orphan",
    )
    runs: Mapped[list["TestRun"]] = relationship(
        back_populates="environment",
        cascade="all, delete-orphan",
    )


class EnvironmentVariable(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "environment_variable"
    __table_args__ = (
        Index(
            "ix_environment_variable_environment_id_key_active",
            "environment_id",
            "key",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
            sqlite_where=text("deleted_at IS NULL"),
        ),
    )

    environment_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("environment.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    key: Mapped[str] = mapped_column(String(128), nullable=False)
    value: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_secret: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    environment: Mapped[Environment] = relationship(back_populates="variables")


from app.models.mock import MockEndpoint  # noqa: E402
from app.models.project import Project  # noqa: E402
from app.models.test_run import TestRun  # noqa: E402
