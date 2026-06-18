from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.models.environment import Environment, EnvironmentVariable
from app.schemas.environment import (
    EnvironmentCreate,
    EnvironmentStatus,
    EnvironmentUpdate,
    EnvironmentVariableCreate,
    EnvironmentVariableUpdate,
)
from app.services.project import get_project

SECRET_MASK = "******"


async def list_environments(db: AsyncSession, project_id: UUID) -> list[Environment]:
    await get_project(db, project_id)
    result = await db.scalars(
        select(Environment)
        .where(Environment.project_id == project_id, Environment.deleted_at.is_(None))
        .order_by(Environment.created_at.desc()),
    )
    return list(result)


async def get_environment(
    db: AsyncSession,
    project_id: UUID,
    environment_id: UUID,
) -> Environment:
    environment = await db.get(Environment, environment_id)
    if (
        environment is None
        or environment.project_id != project_id
        or environment.deleted_at is not None
    ):
        raise AppException("environment not found", code=40405, status_code=404)
    return environment


async def ensure_environment_code_available(
    db: AsyncSession,
    project_id: UUID,
    code: str,
    *,
    exclude_environment_id: Optional[UUID] = None,
) -> None:
    query = select(Environment).where(
        Environment.project_id == project_id,
        Environment.code == code,
        Environment.deleted_at.is_(None),
    )
    if exclude_environment_id:
        query = query.where(Environment.id != exclude_environment_id)

    existing = await db.scalar(query)
    if existing is not None:
        raise AppException("environment code already exists", code=40904, status_code=409)


async def create_environment(
    db: AsyncSession,
    project_id: UUID,
    payload: EnvironmentCreate,
) -> Environment:
    await get_project(db, project_id)
    await ensure_environment_code_available(db, project_id, payload.code)

    environment = Environment(
        project_id=project_id,
        name=payload.name,
        code=payload.code,
        base_url=payload.base_url,
        description=payload.description,
        status=payload.status.value,
    )
    db.add(environment)
    await db.commit()
    await db.refresh(environment)
    return environment


async def update_environment(
    db: AsyncSession,
    project_id: UUID,
    environment_id: UUID,
    payload: EnvironmentUpdate,
) -> Environment:
    environment = await get_environment(db, project_id, environment_id)
    updates = payload.model_dump(exclude_unset=True)

    if "code" in updates:
        await ensure_environment_code_available(
            db,
            project_id,
            updates["code"],
            exclude_environment_id=environment.id,
        )

    for field, value in updates.items():
        if field == "status" and value is not None:
            value = value.value
        setattr(environment, field, value)

    await db.commit()
    await db.refresh(environment)
    return environment


async def update_environment_status(
    db: AsyncSession,
    project_id: UUID,
    environment_id: UUID,
    status: EnvironmentStatus,
) -> Environment:
    environment = await get_environment(db, project_id, environment_id)
    environment.status = status.value
    await db.commit()
    await db.refresh(environment)
    return environment


async def delete_environment(db: AsyncSession, project_id: UUID, environment_id: UUID) -> None:
    environment = await get_environment(db, project_id, environment_id)
    environment.deleted_at = datetime.utcnow()
    await db.commit()


async def list_environment_variables(
    db: AsyncSession,
    project_id: UUID,
    environment_id: UUID,
) -> list[EnvironmentVariable]:
    await get_environment(db, project_id, environment_id)
    result = await db.scalars(
        select(EnvironmentVariable)
        .where(
            EnvironmentVariable.environment_id == environment_id,
            EnvironmentVariable.deleted_at.is_(None),
        )
        .order_by(EnvironmentVariable.created_at.desc()),
    )
    return list(result)


async def get_environment_variable(
    db: AsyncSession,
    project_id: UUID,
    environment_id: UUID,
    variable_id: UUID,
) -> EnvironmentVariable:
    await get_environment(db, project_id, environment_id)
    variable = await db.get(EnvironmentVariable, variable_id)
    if (
        variable is None
        or variable.environment_id != environment_id
        or variable.deleted_at is not None
    ):
        raise AppException("environment variable not found", code=40406, status_code=404)
    return variable


async def ensure_variable_key_available(
    db: AsyncSession,
    environment_id: UUID,
    key: str,
    *,
    exclude_variable_id: Optional[UUID] = None,
) -> None:
    query = select(EnvironmentVariable).where(
        EnvironmentVariable.environment_id == environment_id,
        EnvironmentVariable.key == key,
        EnvironmentVariable.deleted_at.is_(None),
    )
    if exclude_variable_id:
        query = query.where(EnvironmentVariable.id != exclude_variable_id)

    existing = await db.scalar(query)
    if existing is not None:
        raise AppException("environment variable key already exists", code=40905, status_code=409)


async def create_environment_variable(
    db: AsyncSession,
    project_id: UUID,
    environment_id: UUID,
    payload: EnvironmentVariableCreate,
) -> EnvironmentVariable:
    await get_environment(db, project_id, environment_id)
    await ensure_variable_key_available(db, environment_id, payload.key)

    variable = EnvironmentVariable(
        environment_id=environment_id,
        key=payload.key,
        value=payload.value,
        is_secret=payload.is_secret,
        description=payload.description,
    )
    db.add(variable)
    await db.commit()
    await db.refresh(variable)
    return variable


async def update_environment_variable(
    db: AsyncSession,
    project_id: UUID,
    environment_id: UUID,
    variable_id: UUID,
    payload: EnvironmentVariableUpdate,
) -> EnvironmentVariable:
    variable = await get_environment_variable(db, project_id, environment_id, variable_id)
    updates = payload.model_dump(exclude_unset=True)

    if "key" in updates:
        await ensure_variable_key_available(
            db,
            environment_id,
            updates["key"],
            exclude_variable_id=variable.id,
        )

    for field, value in updates.items():
        setattr(variable, field, value)

    await db.commit()
    await db.refresh(variable)
    return variable


async def delete_environment_variable(
    db: AsyncSession,
    project_id: UUID,
    environment_id: UUID,
    variable_id: UUID,
) -> None:
    variable = await get_environment_variable(db, project_id, environment_id, variable_id)
    variable.deleted_at = datetime.utcnow()
    await db.commit()
