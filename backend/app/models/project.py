from typing import Optional
from uuid import UUID

from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Project(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "project"

    name: Mapped[str] = mapped_column(String(128), nullable=False)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    owner_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("user_account.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(32), default="active", nullable=False)

    owner: Mapped[Optional["UserAccount"]] = relationship(back_populates="owned_projects")
    modules: Mapped[list["ProjectModule"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    members: Mapped[list["ProjectMember"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    environments: Mapped[list["Environment"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    cases: Mapped[list["TestCase"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    suites: Mapped[list["TestSuite"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    mock_endpoints: Mapped[list["MockEndpoint"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    runs: Mapped[list["TestRun"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )


class ProjectMember(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "project_member"
    __table_args__ = (
        UniqueConstraint("project_id", "user_id", name="uq_project_member_project_id_user_id"),
    )

    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("user_account.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role_in_project: Mapped[str] = mapped_column(String(64), default="member", nullable=False)

    project: Mapped[Project] = relationship(back_populates="members")
    user: Mapped["UserAccount"] = relationship(back_populates="project_memberships")


class ProjectModule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "project_module"
    __table_args__ = (
        UniqueConstraint("project_id", "code", name="uq_project_module_project_id_code"),
    )

    project_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    parent_id: Mapped[Optional[UUID]] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("project_module.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    project: Mapped[Project] = relationship(back_populates="modules")
    parent: Mapped[Optional["ProjectModule"]] = relationship(
        remote_side="ProjectModule.id",
        back_populates="children",
    )
    children: Mapped[list["ProjectModule"]] = relationship(back_populates="parent")


from app.models.environment import Environment  # noqa: E402
from app.models.mock import MockEndpoint  # noqa: E402
from app.models.test_case import TestCase  # noqa: E402
from app.models.test_run import TestRun  # noqa: E402
from app.models.test_suite import TestSuite  # noqa: E402
from app.models.user import UserAccount  # noqa: E402
