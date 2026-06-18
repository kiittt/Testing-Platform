from typing import TYPE_CHECKING, Any, Optional
from uuid import UUID

from sqlalchemy import JSON, ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.project import Project, ProjectModule
    from app.models.user import UserAccount

json_type = JSON().with_variant(JSONB, "postgresql")


class TestCase(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "test_case"

    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    module_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("project_module.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    case_type: Mapped[str] = mapped_column(String(32), default="api", nullable=False)
    priority: Mapped[str] = mapped_column(String(16), default="P1", nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), default="draft", nullable=False, index=True)
    owner_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("user_account.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    tags: Mapped[list[str]] = mapped_column(json_type, default=list, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    project: Mapped["Project"] = relationship(back_populates="cases")
    module: Mapped[Optional["ProjectModule"]] = relationship()
    owner: Mapped[Optional["UserAccount"]] = relationship()
    steps: Mapped[list["TestCaseStep"]] = relationship(
        back_populates="case",
        cascade="all, delete-orphan",
    )
    variables: Mapped[list["TestCaseVariable"]] = relationship(
        back_populates="case",
        cascade="all, delete-orphan",
    )


class TestCaseStep(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "test_case_step"

    case_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("test_case.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    step_order: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    step_type: Mapped[str] = mapped_column(String(32), default="api", nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    config: Mapped[dict[str, Any]] = mapped_column(json_type, default=dict, nullable=False)
    assertion: Mapped[dict[str, Any]] = mapped_column(json_type, default=dict, nullable=False)

    case: Mapped[TestCase] = relationship(back_populates="steps")


class TestCaseVariable(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "test_case_variable"
    __table_args__ = (
        Index(
            "ix_test_case_variable_case_id_key_active",
            "case_id",
            "key",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
            sqlite_where=text("deleted_at IS NULL"),
        ),
    )

    case_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("test_case.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    key: Mapped[str] = mapped_column(String(128), nullable=False)
    value: Mapped[str] = mapped_column(Text, default="", nullable=False)
    source: Mapped[str] = mapped_column(String(32), default="static", nullable=False)

    case: Mapped[TestCase] = relationship(back_populates="variables")
