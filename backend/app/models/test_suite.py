from typing import TYPE_CHECKING, Optional
from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.project import Project
    from app.models.test_case import TestCase
    from app.models.test_run import TestRun
    from app.models.user import UserAccount


class TestSuite(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "test_suite"

    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    suite_type: Mapped[str] = mapped_column(
        String(32),
        default="custom",
        nullable=False,
        index=True,
    )
    priority: Mapped[str] = mapped_column(String(16), default="P1", nullable=False, index=True)
    owner_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("user_account.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    schedule_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    cron_expr: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False, index=True)

    project: Mapped["Project"] = relationship(back_populates="suites")
    owner: Mapped[Optional["UserAccount"]] = relationship()
    cases: Mapped[list["TestSuiteCase"]] = relationship(
        back_populates="suite",
        cascade="all, delete-orphan",
    )
    runs: Mapped[list["TestRun"]] = relationship(
        back_populates="suite",
        cascade="all, delete-orphan",
    )


class TestSuiteCase(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "test_suite_case"
    __table_args__ = (
        Index(
            "ix_test_suite_case_suite_id_case_id_active",
            "suite_id",
            "case_id",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
            sqlite_where=text("deleted_at IS NULL"),
        ),
    )

    suite_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("test_suite.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    case_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("test_case.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    run_order: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    suite: Mapped[TestSuite] = relationship(back_populates="cases")
    case: Mapped["TestCase"] = relationship()
