from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.response import ApiResponse, success
from app.db.session import get_db
from app.schemas.auth import AuthUser
from app.schemas.pagination import PageResult
from app.schemas.project import (
    ProjectCreate,
    ProjectMemberCreate,
    ProjectMemberRead,
    ProjectMemberUpdate,
    ProjectModuleCreate,
    ProjectModuleRead,
    ProjectModuleUpdate,
    ProjectRead,
    ProjectStatus,
    ProjectStatusUpdate,
    ProjectUpdate,
)
from app.services.project import (
    create_project,
    create_project_member,
    create_project_module,
    delete_project,
    delete_project_member,
    delete_project_module,
    get_project,
    get_project_member,
    get_project_module,
    list_project_members,
    list_project_modules,
    list_projects,
    update_project,
    update_project_member,
    update_project_module,
    update_project_status,
)

router = APIRouter(prefix="/projects")


def to_member_read(member: object) -> ProjectMemberRead:
    return ProjectMemberRead(
        id=member.id,
        project_id=member.project_id,
        user_id=member.user_id,
        username=member.user.username,
        display_name=member.user.display_name,
        email=member.user.email,
        role_in_project=member.role_in_project,
        created_at=member.created_at,
        updated_at=member.updated_at,
    )


@router.get("", response_model=ApiResponse[PageResult[ProjectRead]])
async def list_project_api(
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    keyword: Annotated[Optional[str], Query(max_length=128)] = None,
    status_filter: Annotated[Optional[ProjectStatus], Query(alias="status")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ApiResponse[PageResult[ProjectRead]]:
    items, total = await list_projects(
        db,
        keyword=keyword,
        status=status_filter,
        page=page,
        page_size=page_size,
    )
    return success(
        PageResult[ProjectRead](
            items=[ProjectRead.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
        ),
    )


@router.post("", response_model=ApiResponse[ProjectRead], status_code=status.HTTP_201_CREATED)
async def create_project_api(
    payload: ProjectCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[ProjectRead]:
    project = await create_project(db, payload)
    return success(ProjectRead.model_validate(project))


@router.get("/{project_id}", response_model=ApiResponse[ProjectRead])
async def get_project_api(
    project_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[ProjectRead]:
    project = await get_project(db, project_id)
    return success(ProjectRead.model_validate(project))


@router.put("/{project_id}", response_model=ApiResponse[ProjectRead])
async def update_project_api(
    project_id: UUID,
    payload: ProjectUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[ProjectRead]:
    project = await update_project(db, project_id, payload)
    return success(ProjectRead.model_validate(project))


@router.patch("/{project_id}/status", response_model=ApiResponse[ProjectRead])
async def update_project_status_api(
    project_id: UUID,
    payload: ProjectStatusUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[ProjectRead]:
    project = await update_project_status(db, project_id, payload.status)
    return success(ProjectRead.model_validate(project))


@router.delete("/{project_id}", response_model=ApiResponse[None])
async def delete_project_api(
    project_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_project(db, project_id)
    return success(None)


@router.get("/{project_id}/modules", response_model=ApiResponse[list[ProjectModuleRead]])
async def list_project_modules_api(
    project_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[list[ProjectModuleRead]]:
    modules = await list_project_modules(db, project_id)
    return success([ProjectModuleRead.model_validate(module) for module in modules])


@router.post(
    "/{project_id}/modules",
    response_model=ApiResponse[ProjectModuleRead],
    status_code=status.HTTP_201_CREATED,
)
async def create_project_module_api(
    project_id: UUID,
    payload: ProjectModuleCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[ProjectModuleRead]:
    module = await create_project_module(db, project_id, payload)
    return success(ProjectModuleRead.model_validate(module))


@router.get("/{project_id}/modules/{module_id}", response_model=ApiResponse[ProjectModuleRead])
async def get_project_module_api(
    project_id: UUID,
    module_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[ProjectModuleRead]:
    module = await get_project_module(db, project_id, module_id)
    return success(ProjectModuleRead.model_validate(module))


@router.put("/{project_id}/modules/{module_id}", response_model=ApiResponse[ProjectModuleRead])
async def update_project_module_api(
    project_id: UUID,
    module_id: UUID,
    payload: ProjectModuleUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[ProjectModuleRead]:
    module = await update_project_module(db, project_id, module_id, payload)
    return success(ProjectModuleRead.model_validate(module))


@router.delete("/{project_id}/modules/{module_id}", response_model=ApiResponse[None])
async def delete_project_module_api(
    project_id: UUID,
    module_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_project_module(db, project_id, module_id)
    return success(None)


@router.get("/{project_id}/members", response_model=ApiResponse[list[ProjectMemberRead]])
async def list_project_members_api(
    project_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[list[ProjectMemberRead]]:
    members = await list_project_members(db, project_id)
    return success([to_member_read(member) for member in members])


@router.post(
    "/{project_id}/members",
    response_model=ApiResponse[ProjectMemberRead],
    status_code=status.HTTP_201_CREATED,
)
async def create_project_member_api(
    project_id: UUID,
    payload: ProjectMemberCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[ProjectMemberRead]:
    member = await create_project_member(db, project_id, payload)
    return success(to_member_read(member))


@router.get("/{project_id}/members/{member_id}", response_model=ApiResponse[ProjectMemberRead])
async def get_project_member_api(
    project_id: UUID,
    member_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[ProjectMemberRead]:
    member = await get_project_member(db, project_id, member_id)
    return success(to_member_read(member))


@router.put("/{project_id}/members/{member_id}", response_model=ApiResponse[ProjectMemberRead])
async def update_project_member_api(
    project_id: UUID,
    member_id: UUID,
    payload: ProjectMemberUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[ProjectMemberRead]:
    member = await update_project_member(db, project_id, member_id, payload)
    return success(to_member_read(member))


@router.delete("/{project_id}/members/{member_id}", response_model=ApiResponse[None])
async def delete_project_member_api(
    project_id: UUID,
    member_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_project_member(db, project_id, member_id)
    return success(None)
