from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.response import ApiResponse, success
from app.db.session import get_db
from app.schemas.auth import AuthUser
from app.schemas.environment import (
    EnvironmentCreate,
    EnvironmentRead,
    EnvironmentStatusUpdate,
    EnvironmentUpdate,
    EnvironmentVariableCreate,
    EnvironmentVariableRead,
    EnvironmentVariableUpdate,
)
from app.services.environment import (
    SECRET_MASK,
    create_environment,
    create_environment_variable,
    delete_environment,
    delete_environment_variable,
    get_environment,
    get_environment_variable,
    list_environment_variables,
    list_environments,
    update_environment,
    update_environment_status,
    update_environment_variable,
)

router = APIRouter(prefix="/projects/{project_id}/environments")


def to_variable_read(variable: object) -> EnvironmentVariableRead:
    return EnvironmentVariableRead(
        id=variable.id,
        environment_id=variable.environment_id,
        key=variable.key,
        value=SECRET_MASK if variable.is_secret else variable.value,
        is_secret=variable.is_secret,
        description=variable.description,
        created_at=variable.created_at,
        updated_at=variable.updated_at,
    )


@router.get("", response_model=ApiResponse[list[EnvironmentRead]])
async def list_environments_api(
    project_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[list[EnvironmentRead]]:
    environments = await list_environments(db, project_id)
    return success([EnvironmentRead.model_validate(item) for item in environments])


@router.post("", response_model=ApiResponse[EnvironmentRead], status_code=status.HTTP_201_CREATED)
async def create_environment_api(
    project_id: UUID,
    payload: EnvironmentCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[EnvironmentRead]:
    environment = await create_environment(db, project_id, payload)
    return success(EnvironmentRead.model_validate(environment))


@router.get("/{environment_id}", response_model=ApiResponse[EnvironmentRead])
async def get_environment_api(
    project_id: UUID,
    environment_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[EnvironmentRead]:
    environment = await get_environment(db, project_id, environment_id)
    return success(EnvironmentRead.model_validate(environment))


@router.put("/{environment_id}", response_model=ApiResponse[EnvironmentRead])
async def update_environment_api(
    project_id: UUID,
    environment_id: UUID,
    payload: EnvironmentUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[EnvironmentRead]:
    environment = await update_environment(db, project_id, environment_id, payload)
    return success(EnvironmentRead.model_validate(environment))


@router.patch("/{environment_id}/status", response_model=ApiResponse[EnvironmentRead])
async def update_environment_status_api(
    project_id: UUID,
    environment_id: UUID,
    payload: EnvironmentStatusUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[EnvironmentRead]:
    environment = await update_environment_status(db, project_id, environment_id, payload.status)
    return success(EnvironmentRead.model_validate(environment))


@router.delete("/{environment_id}", response_model=ApiResponse[None])
async def delete_environment_api(
    project_id: UUID,
    environment_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_environment(db, project_id, environment_id)
    return success(None)


@router.get(
    "/{environment_id}/variables",
    response_model=ApiResponse[list[EnvironmentVariableRead]],
)
async def list_environment_variables_api(
    project_id: UUID,
    environment_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[list[EnvironmentVariableRead]]:
    variables = await list_environment_variables(db, project_id, environment_id)
    return success([to_variable_read(variable) for variable in variables])


@router.post(
    "/{environment_id}/variables",
    response_model=ApiResponse[EnvironmentVariableRead],
    status_code=status.HTTP_201_CREATED,
)
async def create_environment_variable_api(
    project_id: UUID,
    environment_id: UUID,
    payload: EnvironmentVariableCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[EnvironmentVariableRead]:
    variable = await create_environment_variable(db, project_id, environment_id, payload)
    return success(to_variable_read(variable))


@router.get(
    "/{environment_id}/variables/{variable_id}",
    response_model=ApiResponse[EnvironmentVariableRead],
)
async def get_environment_variable_api(
    project_id: UUID,
    environment_id: UUID,
    variable_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[EnvironmentVariableRead]:
    variable = await get_environment_variable(db, project_id, environment_id, variable_id)
    return success(to_variable_read(variable))


@router.put(
    "/{environment_id}/variables/{variable_id}",
    response_model=ApiResponse[EnvironmentVariableRead],
)
async def update_environment_variable_api(
    project_id: UUID,
    environment_id: UUID,
    variable_id: UUID,
    payload: EnvironmentVariableUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[EnvironmentVariableRead]:
    variable = await update_environment_variable(
        db,
        project_id,
        environment_id,
        variable_id,
        payload,
    )
    return success(to_variable_read(variable))


@router.delete("/{environment_id}/variables/{variable_id}", response_model=ApiResponse[None])
async def delete_environment_variable_api(
    project_id: UUID,
    environment_id: UUID,
    variable_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_environment_variable(db, project_id, environment_id, variable_id)
    return success(None)
