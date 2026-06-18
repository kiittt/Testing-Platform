from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.response import ApiResponse, success
from app.db.session import get_db
from app.schemas.auth import AuthUser
from app.schemas.mock import (
    MockEndpointCreate,
    MockEndpointRead,
    MockEndpointStatus,
    MockEndpointStatusUpdate,
    MockEndpointUpdate,
    MockMethod,
    MockRuleCreate,
    MockRuleRead,
    MockRuleUpdate,
)
from app.schemas.pagination import PageResult
from app.services.mock import (
    create_mock_endpoint,
    create_mock_rule,
    delete_mock_endpoint,
    delete_mock_rule,
    get_mock_endpoint,
    get_mock_rule,
    list_mock_endpoints,
    list_mock_rules,
    update_mock_endpoint,
    update_mock_endpoint_status,
    update_mock_rule,
)

router = APIRouter(prefix="/projects/{project_id}/mocks")


@router.get("", response_model=ApiResponse[PageResult[MockEndpointRead]])
async def list_mock_endpoints_api(
    project_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    keyword: Annotated[Optional[str], Query(max_length=128)] = None,
    environment_id: Optional[UUID] = None,
    method: Optional[MockMethod] = None,
    status_filter: Annotated[Optional[MockEndpointStatus], Query(alias="status")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ApiResponse[PageResult[MockEndpointRead]]:
    items, total = await list_mock_endpoints(
        db,
        project_id,
        keyword=keyword,
        environment_id=environment_id,
        method=method,
        status=status_filter,
        page=page,
        page_size=page_size,
    )
    return success(
        PageResult[MockEndpointRead](
            items=[MockEndpointRead.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
        ),
    )


@router.post("", response_model=ApiResponse[MockEndpointRead], status_code=status.HTTP_201_CREATED)
async def create_mock_endpoint_api(
    project_id: UUID,
    payload: MockEndpointCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[MockEndpointRead]:
    endpoint = await create_mock_endpoint(db, project_id, payload)
    return success(MockEndpointRead.model_validate(endpoint))


@router.get("/{endpoint_id}", response_model=ApiResponse[MockEndpointRead])
async def get_mock_endpoint_api(
    project_id: UUID,
    endpoint_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[MockEndpointRead]:
    endpoint = await get_mock_endpoint(db, project_id, endpoint_id)
    return success(MockEndpointRead.model_validate(endpoint))


@router.put("/{endpoint_id}", response_model=ApiResponse[MockEndpointRead])
async def update_mock_endpoint_api(
    project_id: UUID,
    endpoint_id: UUID,
    payload: MockEndpointUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[MockEndpointRead]:
    endpoint = await update_mock_endpoint(db, project_id, endpoint_id, payload)
    return success(MockEndpointRead.model_validate(endpoint))


@router.patch("/{endpoint_id}/status", response_model=ApiResponse[MockEndpointRead])
async def update_mock_endpoint_status_api(
    project_id: UUID,
    endpoint_id: UUID,
    payload: MockEndpointStatusUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[MockEndpointRead]:
    endpoint = await update_mock_endpoint_status(db, project_id, endpoint_id, payload.status)
    return success(MockEndpointRead.model_validate(endpoint))


@router.delete("/{endpoint_id}", response_model=ApiResponse[None])
async def delete_mock_endpoint_api(
    project_id: UUID,
    endpoint_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_mock_endpoint(db, project_id, endpoint_id)
    return success(None)


@router.get("/{endpoint_id}/rules", response_model=ApiResponse[list[MockRuleRead]])
async def list_mock_rules_api(
    project_id: UUID,
    endpoint_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[list[MockRuleRead]]:
    rules = await list_mock_rules(db, project_id, endpoint_id)
    return success([MockRuleRead.model_validate(rule) for rule in rules])


@router.post(
    "/{endpoint_id}/rules",
    response_model=ApiResponse[MockRuleRead],
    status_code=status.HTTP_201_CREATED,
)
async def create_mock_rule_api(
    project_id: UUID,
    endpoint_id: UUID,
    payload: MockRuleCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[MockRuleRead]:
    rule = await create_mock_rule(db, project_id, endpoint_id, payload)
    return success(MockRuleRead.model_validate(rule))


@router.get("/{endpoint_id}/rules/{rule_id}", response_model=ApiResponse[MockRuleRead])
async def get_mock_rule_api(
    project_id: UUID,
    endpoint_id: UUID,
    rule_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[MockRuleRead]:
    rule = await get_mock_rule(db, project_id, endpoint_id, rule_id)
    return success(MockRuleRead.model_validate(rule))


@router.put("/{endpoint_id}/rules/{rule_id}", response_model=ApiResponse[MockRuleRead])
async def update_mock_rule_api(
    project_id: UUID,
    endpoint_id: UUID,
    rule_id: UUID,
    payload: MockRuleUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[MockRuleRead]:
    rule = await update_mock_rule(db, project_id, endpoint_id, rule_id, payload)
    return success(MockRuleRead.model_validate(rule))


@router.delete("/{endpoint_id}/rules/{rule_id}", response_model=ApiResponse[None])
async def delete_mock_rule_api(
    project_id: UUID,
    endpoint_id: UUID,
    rule_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_mock_rule(db, project_id, endpoint_id, rule_id)
    return success(None)
