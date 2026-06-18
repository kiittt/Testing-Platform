from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.response import ApiResponse, success
from app.db.session import get_db
from app.schemas.auth import AuthUser
from app.schemas.pagination import PageResult
from app.schemas.test_suite import (
    SuitePriority,
    SuiteStatus,
    SuiteType,
    TestSuiteCaseCreate,
    TestSuiteCaseRead,
    TestSuiteCaseUpdate,
    TestSuiteCreate,
    TestSuiteRead,
    TestSuiteStatusUpdate,
    TestSuiteUpdate,
)
from app.services.test_suite import (
    create_test_suite,
    create_test_suite_case,
    delete_test_suite,
    delete_test_suite_case,
    get_test_suite,
    get_test_suite_case,
    list_test_suite_cases,
    list_test_suites,
    update_test_suite,
    update_test_suite_case,
    update_test_suite_status,
)

router = APIRouter(prefix="/projects/{project_id}/suites")


@router.get("", response_model=ApiResponse[PageResult[TestSuiteRead]])
async def list_test_suites_api(
    project_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    keyword: Annotated[Optional[str], Query(max_length=128)] = None,
    suite_type: Optional[SuiteType] = None,
    priority: Optional[SuitePriority] = None,
    status_filter: Annotated[Optional[SuiteStatus], Query(alias="status")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ApiResponse[PageResult[TestSuiteRead]]:
    items, total = await list_test_suites(
        db,
        project_id,
        keyword=keyword,
        suite_type=suite_type,
        priority=priority,
        status=status_filter,
        page=page,
        page_size=page_size,
    )
    return success(
        PageResult[TestSuiteRead](
            items=[TestSuiteRead.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
        ),
    )


@router.post("", response_model=ApiResponse[TestSuiteRead], status_code=status.HTTP_201_CREATED)
async def create_test_suite_api(
    project_id: UUID,
    payload: TestSuiteCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestSuiteRead]:
    suite = await create_test_suite(db, project_id, payload)
    return success(TestSuiteRead.model_validate(suite))


@router.get("/{suite_id}", response_model=ApiResponse[TestSuiteRead])
async def get_test_suite_api(
    project_id: UUID,
    suite_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestSuiteRead]:
    suite = await get_test_suite(db, project_id, suite_id)
    return success(TestSuiteRead.model_validate(suite))


@router.put("/{suite_id}", response_model=ApiResponse[TestSuiteRead])
async def update_test_suite_api(
    project_id: UUID,
    suite_id: UUID,
    payload: TestSuiteUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestSuiteRead]:
    suite = await update_test_suite(db, project_id, suite_id, payload)
    return success(TestSuiteRead.model_validate(suite))


@router.patch("/{suite_id}/status", response_model=ApiResponse[TestSuiteRead])
async def update_test_suite_status_api(
    project_id: UUID,
    suite_id: UUID,
    payload: TestSuiteStatusUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestSuiteRead]:
    suite = await update_test_suite_status(db, project_id, suite_id, payload.status)
    return success(TestSuiteRead.model_validate(suite))


@router.delete("/{suite_id}", response_model=ApiResponse[None])
async def delete_test_suite_api(
    project_id: UUID,
    suite_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_test_suite(db, project_id, suite_id)
    return success(None)


@router.get("/{suite_id}/cases", response_model=ApiResponse[list[TestSuiteCaseRead]])
async def list_test_suite_cases_api(
    project_id: UUID,
    suite_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[list[TestSuiteCaseRead]]:
    suite_cases = await list_test_suite_cases(db, project_id, suite_id)
    return success([TestSuiteCaseRead.model_validate(item) for item in suite_cases])


@router.post(
    "/{suite_id}/cases",
    response_model=ApiResponse[TestSuiteCaseRead],
    status_code=status.HTTP_201_CREATED,
)
async def create_test_suite_case_api(
    project_id: UUID,
    suite_id: UUID,
    payload: TestSuiteCaseCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestSuiteCaseRead]:
    suite_case = await create_test_suite_case(db, project_id, suite_id, payload)
    return success(TestSuiteCaseRead.model_validate(suite_case))


@router.get("/{suite_id}/cases/{suite_case_id}", response_model=ApiResponse[TestSuiteCaseRead])
async def get_test_suite_case_api(
    project_id: UUID,
    suite_id: UUID,
    suite_case_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestSuiteCaseRead]:
    suite_case = await get_test_suite_case(db, project_id, suite_id, suite_case_id)
    return success(TestSuiteCaseRead.model_validate(suite_case))


@router.put("/{suite_id}/cases/{suite_case_id}", response_model=ApiResponse[TestSuiteCaseRead])
async def update_test_suite_case_api(
    project_id: UUID,
    suite_id: UUID,
    suite_case_id: UUID,
    payload: TestSuiteCaseUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestSuiteCaseRead]:
    suite_case = await update_test_suite_case(db, project_id, suite_id, suite_case_id, payload)
    return success(TestSuiteCaseRead.model_validate(suite_case))


@router.delete("/{suite_id}/cases/{suite_case_id}", response_model=ApiResponse[None])
async def delete_test_suite_case_api(
    project_id: UUID,
    suite_id: UUID,
    suite_case_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_test_suite_case(db, project_id, suite_id, suite_case_id)
    return success(None)
