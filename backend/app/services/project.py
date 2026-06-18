from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import AppException
from app.core.security import get_password_hash
from app.models.project import Project, ProjectMember, ProjectModule
from app.models.user import UserAccount
from app.schemas.project import (
    ProjectCreate,
    ProjectMemberCreate,
    ProjectMemberUpdate,
    ProjectModuleCreate,
    ProjectModuleUpdate,
    ProjectStatus,
    ProjectUpdate,
)


def _active_project_query() -> Select[tuple[Project]]:
    return select(Project).where(Project.deleted_at.is_(None))


async def list_projects(
    db: AsyncSession,
    *,
    keyword: Optional[str] = None,
    status: Optional[ProjectStatus] = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[Project], int]:
    query = _active_project_query()

    if keyword:
        pattern = f"%{keyword}%"
        query = query.where(or_(Project.name.ilike(pattern), Project.code.ilike(pattern)))

    if status:
        query = query.where(Project.status == status.value)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    result = await db.scalars(
        query.order_by(Project.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size),
    )
    return list(result), int(total or 0)


async def get_project(db: AsyncSession, project_id: UUID) -> Project:
    project = await db.get(Project, project_id)
    if project is None or project.deleted_at is not None:
        raise AppException("project not found", code=40401, status_code=404)
    return project


async def ensure_project_code_available(
    db: AsyncSession,
    code: str,
    *,
    exclude_project_id: Optional[UUID] = None,
) -> None:
    query = select(Project).where(Project.code == code, Project.deleted_at.is_(None))
    if exclude_project_id:
        query = query.where(Project.id != exclude_project_id)

    existing = await db.scalar(query)
    if existing is not None:
        raise AppException("project code already exists", code=40901, status_code=409)


async def create_project(db: AsyncSession, payload: ProjectCreate) -> Project:
    await ensure_project_code_available(db, payload.code)
    project = Project(
        name=payload.name,
        code=payload.code,
        description=payload.description,
        owner_id=payload.owner_id,
        status=payload.status.value,
    )
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return project


async def update_project(db: AsyncSession, project_id: UUID, payload: ProjectUpdate) -> Project:
    project = await get_project(db, project_id)
    updates = payload.model_dump(exclude_unset=True)

    if "code" in updates:
        await ensure_project_code_available(
            db,
            updates["code"],
            exclude_project_id=project.id,
        )

    for field, value in updates.items():
        if field == "status" and value is not None:
            value = value.value
        setattr(project, field, value)

    await db.commit()
    await db.refresh(project)
    return project


async def update_project_status(
    db: AsyncSession,
    project_id: UUID,
    status: ProjectStatus,
) -> Project:
    project = await get_project(db, project_id)
    project.status = status.value
    await db.commit()
    await db.refresh(project)
    return project


async def delete_project(db: AsyncSession, project_id: UUID) -> None:
    project = await get_project(db, project_id)
    project.deleted_at = datetime.utcnow()
    await db.commit()


async def list_project_modules(db: AsyncSession, project_id: UUID) -> list[ProjectModule]:
    await get_project(db, project_id)
    result = await db.scalars(
        select(ProjectModule)
        .where(ProjectModule.project_id == project_id, ProjectModule.deleted_at.is_(None))
        .order_by(ProjectModule.sort_order.asc(), ProjectModule.created_at.desc()),
    )
    return list(result)


async def get_project_module(
    db: AsyncSession,
    project_id: UUID,
    module_id: UUID,
) -> ProjectModule:
    module = await db.get(ProjectModule, module_id)
    if module is None or module.project_id != project_id or module.deleted_at is not None:
        raise AppException("project module not found", code=40402, status_code=404)
    return module


async def ensure_module_code_available(
    db: AsyncSession,
    project_id: UUID,
    code: str,
    *,
    exclude_module_id: Optional[UUID] = None,
) -> None:
    query = select(ProjectModule).where(
        ProjectModule.project_id == project_id,
        ProjectModule.code == code,
        ProjectModule.deleted_at.is_(None),
    )
    if exclude_module_id:
        query = query.where(ProjectModule.id != exclude_module_id)

    existing = await db.scalar(query)
    if existing is not None:
        raise AppException("project module code already exists", code=40902, status_code=409)


async def validate_parent_module(
    db: AsyncSession,
    project_id: UUID,
    parent_id: Optional[UUID],
    *,
    exclude_module_id: Optional[UUID] = None,
) -> None:
    if parent_id is None:
        return
    if exclude_module_id and parent_id == exclude_module_id:
        raise AppException("module parent cannot be itself", code=40002, status_code=400)
    await get_project_module(db, project_id, parent_id)


async def create_project_module(
    db: AsyncSession,
    project_id: UUID,
    payload: ProjectModuleCreate,
) -> ProjectModule:
    await get_project(db, project_id)
    await ensure_module_code_available(db, project_id, payload.code)
    await validate_parent_module(db, project_id, payload.parent_id)

    module = ProjectModule(
        project_id=project_id,
        name=payload.name,
        code=payload.code,
        parent_id=payload.parent_id,
        sort_order=payload.sort_order,
    )
    db.add(module)
    await db.commit()
    await db.refresh(module)
    return module


async def update_project_module(
    db: AsyncSession,
    project_id: UUID,
    module_id: UUID,
    payload: ProjectModuleUpdate,
) -> ProjectModule:
    module = await get_project_module(db, project_id, module_id)
    updates = payload.model_dump(exclude_unset=True)

    if "code" in updates:
        await ensure_module_code_available(
            db,
            project_id,
            updates["code"],
            exclude_module_id=module.id,
        )
    if "parent_id" in updates:
        await validate_parent_module(
            db,
            project_id,
            updates["parent_id"],
            exclude_module_id=module.id,
        )

    for field, value in updates.items():
        setattr(module, field, value)

    await db.commit()
    await db.refresh(module)
    return module


async def delete_project_module(db: AsyncSession, project_id: UUID, module_id: UUID) -> None:
    module = await get_project_module(db, project_id, module_id)
    module.deleted_at = datetime.utcnow()
    await db.commit()


async def list_project_members(db: AsyncSession, project_id: UUID) -> list[ProjectMember]:
    await get_project(db, project_id)
    result = await db.scalars(
        select(ProjectMember)
        .options(selectinload(ProjectMember.user))
        .where(ProjectMember.project_id == project_id)
        .order_by(ProjectMember.created_at.desc()),
    )
    return list(result)


async def get_project_member(
    db: AsyncSession,
    project_id: UUID,
    member_id: UUID,
) -> ProjectMember:
    member = await db.scalar(
        select(ProjectMember)
        .options(selectinload(ProjectMember.user))
        .where(ProjectMember.id == member_id, ProjectMember.project_id == project_id),
    )
    if member is None:
        raise AppException("project member not found", code=40403, status_code=404)
    return member


async def ensure_member_available(db: AsyncSession, project_id: UUID, user_id: UUID) -> None:
    existing = await db.scalar(
        select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        ),
    )
    if existing is not None:
        raise AppException("project member already exists", code=40903, status_code=409)


async def resolve_member_user(db: AsyncSession, payload: ProjectMemberCreate) -> UserAccount:
    if payload.user_id:
        user = await db.get(UserAccount, payload.user_id)
        if user is None:
            raise AppException("user not found", code=40404, status_code=404)
        return user

    if not payload.username:
        raise AppException(
            "username is required when user_id is empty",
            code=40003,
            status_code=400,
        )

    user = await db.scalar(select(UserAccount).where(UserAccount.username == payload.username))
    if user is not None:
        return user

    display_name = payload.display_name or payload.username
    email = payload.email or f"{payload.username}@example.test"
    user = UserAccount(
        username=payload.username,
        display_name=display_name,
        email=email,
        password_hash=get_password_hash("ChangeMe123"),
        status="active",
        is_superuser=False,
    )
    db.add(user)
    await db.flush()
    return user


async def create_project_member(
    db: AsyncSession,
    project_id: UUID,
    payload: ProjectMemberCreate,
) -> ProjectMember:
    await get_project(db, project_id)
    user = await resolve_member_user(db, payload)
    await ensure_member_available(db, project_id, user.id)

    member = ProjectMember(
        project_id=project_id,
        user_id=user.id,
        role_in_project=payload.role_in_project,
    )
    db.add(member)
    await db.commit()
    return await get_project_member(db, project_id, member.id)


async def update_project_member(
    db: AsyncSession,
    project_id: UUID,
    member_id: UUID,
    payload: ProjectMemberUpdate,
) -> ProjectMember:
    member = await get_project_member(db, project_id, member_id)
    member.role_in_project = payload.role_in_project
    await db.commit()
    await db.refresh(member)
    return await get_project_member(db, project_id, member_id)


async def delete_project_member(db: AsyncSession, project_id: UUID, member_id: UUID) -> None:
    member = await get_project_member(db, project_id, member_id)
    await db.delete(member)
    await db.commit()
