from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.models.mock import MockEndpoint, MockRule
from app.models.user import UserAccount
from app.schemas.mock import (
    MockEndpointCreate,
    MockEndpointStatus,
    MockEndpointUpdate,
    MockMethod,
    MockRuleCreate,
    MockRuleUpdate,
)
from app.services.environment import get_environment
from app.services.project import get_project


def _active_endpoint_query(project_id: UUID) -> Select[tuple[MockEndpoint]]:
    return select(MockEndpoint).where(
        MockEndpoint.project_id == project_id,
        MockEndpoint.deleted_at.is_(None),
    )


async def validate_endpoint_relations(
    db: AsyncSession,
    project_id: UUID,
    *,
    environment_id: UUID,
    created_by: Optional[UUID] = None,
) -> None:
    await get_project(db, project_id)
    await get_environment(db, project_id, environment_id)

    if created_by is not None:
        user = await db.get(UserAccount, created_by)
        if user is None or user.deleted_at is not None:
            raise AppException("mock endpoint creator not found", code=40414, status_code=404)


async def list_mock_endpoints(
    db: AsyncSession,
    project_id: UUID,
    *,
    keyword: Optional[str] = None,
    environment_id: Optional[UUID] = None,
    method: Optional[MockMethod] = None,
    status: Optional[MockEndpointStatus] = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[MockEndpoint], int]:
    await get_project(db, project_id)
    query = _active_endpoint_query(project_id)

    if keyword:
        pattern = f"%{keyword}%"
        query = query.where(or_(MockEndpoint.name.ilike(pattern), MockEndpoint.path.ilike(pattern)))

    if environment_id is not None:
        query = query.where(MockEndpoint.environment_id == environment_id)

    if method:
        query = query.where(MockEndpoint.method == method.value)

    if status:
        query = query.where(MockEndpoint.status == status.value)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    result = await db.scalars(
        query.order_by(MockEndpoint.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size),
    )
    return list(result), int(total or 0)


async def get_mock_endpoint(
    db: AsyncSession,
    project_id: UUID,
    endpoint_id: UUID,
) -> MockEndpoint:
    endpoint = await db.get(MockEndpoint, endpoint_id)
    if endpoint is None or endpoint.project_id != project_id or endpoint.deleted_at is not None:
        raise AppException("mock endpoint not found", code=40415, status_code=404)
    return endpoint


async def ensure_endpoint_path_available(
    db: AsyncSession,
    project_id: UUID,
    environment_id: UUID,
    method: str,
    path: str,
    *,
    exclude_endpoint_id: Optional[UUID] = None,
) -> None:
    query = select(MockEndpoint).where(
        MockEndpoint.project_id == project_id,
        MockEndpoint.environment_id == environment_id,
        MockEndpoint.method == method,
        MockEndpoint.path == path,
        MockEndpoint.deleted_at.is_(None),
    )
    if exclude_endpoint_id:
        query = query.where(MockEndpoint.id != exclude_endpoint_id)

    existing = await db.scalar(query)
    if existing is not None:
        raise AppException("mock endpoint path already exists", code=40908, status_code=409)


async def create_mock_endpoint(
    db: AsyncSession,
    project_id: UUID,
    payload: MockEndpointCreate,
) -> MockEndpoint:
    await validate_endpoint_relations(
        db,
        project_id,
        environment_id=payload.environment_id,
        created_by=payload.created_by,
    )
    await ensure_endpoint_path_available(
        db,
        project_id,
        payload.environment_id,
        payload.method.value,
        payload.path,
    )

    endpoint = MockEndpoint(
        project_id=project_id,
        environment_id=payload.environment_id,
        name=payload.name,
        method=payload.method.value,
        path=payload.path,
        status=payload.status.value,
        created_by=payload.created_by,
    )
    db.add(endpoint)
    await db.commit()
    await db.refresh(endpoint)
    return endpoint


async def update_mock_endpoint(
    db: AsyncSession,
    project_id: UUID,
    endpoint_id: UUID,
    payload: MockEndpointUpdate,
) -> MockEndpoint:
    endpoint = await get_mock_endpoint(db, project_id, endpoint_id)
    updates = payload.model_dump(exclude_unset=True)

    environment_id = updates.get("environment_id", endpoint.environment_id)
    created_by = updates.get("created_by", endpoint.created_by)
    if "environment_id" in updates or "created_by" in updates:
        await validate_endpoint_relations(
            db,
            project_id,
            environment_id=environment_id,
            created_by=created_by,
        )

    method = updates.get("method", endpoint.method)
    if isinstance(method, MockMethod):
        method = method.value
    path = updates.get("path", endpoint.path)
    if {"environment_id", "method", "path"} & updates.keys():
        await ensure_endpoint_path_available(
            db,
            project_id,
            environment_id,
            method,
            path,
            exclude_endpoint_id=endpoint.id,
        )

    for field, value in updates.items():
        if field in {"method", "status"} and value is not None:
            value = value.value
        setattr(endpoint, field, value)

    await db.commit()
    await db.refresh(endpoint)
    return endpoint


async def update_mock_endpoint_status(
    db: AsyncSession,
    project_id: UUID,
    endpoint_id: UUID,
    status: MockEndpointStatus,
) -> MockEndpoint:
    endpoint = await get_mock_endpoint(db, project_id, endpoint_id)
    endpoint.status = status.value
    await db.commit()
    await db.refresh(endpoint)
    return endpoint


async def delete_mock_endpoint(db: AsyncSession, project_id: UUID, endpoint_id: UUID) -> None:
    endpoint = await get_mock_endpoint(db, project_id, endpoint_id)
    endpoint.deleted_at = datetime.utcnow()
    await db.commit()


async def list_mock_rules(
    db: AsyncSession,
    project_id: UUID,
    endpoint_id: UUID,
) -> list[MockRule]:
    await get_mock_endpoint(db, project_id, endpoint_id)
    result = await db.scalars(
        select(MockRule)
        .where(MockRule.endpoint_id == endpoint_id, MockRule.deleted_at.is_(None))
        .order_by(MockRule.priority.asc(), MockRule.created_at.asc()),
    )
    return list(result)


async def get_mock_rule(
    db: AsyncSession,
    project_id: UUID,
    endpoint_id: UUID,
    rule_id: UUID,
) -> MockRule:
    await get_mock_endpoint(db, project_id, endpoint_id)
    rule = await db.get(MockRule, rule_id)
    if rule is None or rule.endpoint_id != endpoint_id or rule.deleted_at is not None:
        raise AppException("mock rule not found", code=40416, status_code=404)
    return rule


async def ensure_rule_name_available(
    db: AsyncSession,
    endpoint_id: UUID,
    name: str,
    *,
    exclude_rule_id: Optional[UUID] = None,
) -> None:
    query = select(MockRule).where(
        MockRule.endpoint_id == endpoint_id,
        MockRule.name == name,
        MockRule.deleted_at.is_(None),
    )
    if exclude_rule_id:
        query = query.where(MockRule.id != exclude_rule_id)

    existing = await db.scalar(query)
    if existing is not None:
        raise AppException("mock rule name already exists", code=40909, status_code=409)


async def create_mock_rule(
    db: AsyncSession,
    project_id: UUID,
    endpoint_id: UUID,
    payload: MockRuleCreate,
) -> MockRule:
    await get_mock_endpoint(db, project_id, endpoint_id)
    await ensure_rule_name_available(db, endpoint_id, payload.name)

    rule = MockRule(
        endpoint_id=endpoint_id,
        name=payload.name,
        priority=payload.priority,
        match_type=payload.match_type.value,
        match_config=payload.match_config,
        response_status=payload.response_status,
        response_headers=payload.response_headers,
        response_body=payload.response_body,
        delay_ms=payload.delay_ms,
        enabled=payload.enabled,
    )
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


async def update_mock_rule(
    db: AsyncSession,
    project_id: UUID,
    endpoint_id: UUID,
    rule_id: UUID,
    payload: MockRuleUpdate,
) -> MockRule:
    rule = await get_mock_rule(db, project_id, endpoint_id, rule_id)
    updates = payload.model_dump(exclude_unset=True)

    if "name" in updates:
        await ensure_rule_name_available(
            db,
            endpoint_id,
            updates["name"],
            exclude_rule_id=rule.id,
        )

    for field, value in updates.items():
        if field == "match_type" and value is not None:
            value = value.value
        setattr(rule, field, value)

    await db.commit()
    await db.refresh(rule)
    return rule


async def delete_mock_rule(
    db: AsyncSession,
    project_id: UUID,
    endpoint_id: UUID,
    rule_id: UUID,
) -> None:
    rule = await get_mock_rule(db, project_id, endpoint_id, rule_id)
    rule.deleted_at = datetime.utcnow()
    await db.commit()
