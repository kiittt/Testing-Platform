from typing import TYPE_CHECKING, Any, Optional
from uuid import UUID

from sqlalchemy import JSON, Boolean, ForeignKey, Index, Integer, String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.environment import Environment
    from app.models.project import Project
    from app.models.user import UserAccount

json_type = JSON().with_variant(JSONB, "postgresql")


class MockEndpoint(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "mock_endpoint"
    __table_args__ = (
        Index(
            "ix_mock_endpoint_project_env_method_path_active",
            "project_id",
            "environment_id",
            "method",
            "path",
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
    environment_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("environment.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    method: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    path: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False, index=True)
    created_by: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("user_account.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    project: Mapped["Project"] = relationship(back_populates="mock_endpoints")
    environment: Mapped["Environment"] = relationship(back_populates="mock_endpoints")
    creator: Mapped[Optional["UserAccount"]] = relationship()
    rules: Mapped[list["MockRule"]] = relationship(
        back_populates="endpoint",
        cascade="all, delete-orphan",
    )


class MockRule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "mock_rule"
    __table_args__ = (
        Index(
            "ix_mock_rule_endpoint_id_name_active",
            "endpoint_id",
            "name",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
            sqlite_where=text("deleted_at IS NULL"),
        ),
    )

    endpoint_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("mock_endpoint.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    priority: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    match_type: Mapped[str] = mapped_column(String(32), default="exact", nullable=False)
    match_config: Mapped[dict[str, Any]] = mapped_column(json_type, default=dict, nullable=False)
    response_status: Mapped[int] = mapped_column(Integer, default=200, nullable=False)
    response_headers: Mapped[dict[str, Any]] = mapped_column(
        json_type,
        default=dict,
        nullable=False,
    )
    response_body: Mapped[Any] = mapped_column(json_type, default=dict, nullable=False)
    delay_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    endpoint: Mapped[MockEndpoint] = relationship(back_populates="rules")
