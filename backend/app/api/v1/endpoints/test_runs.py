from datetime import datetime
from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.response import ApiResponse, success
from app.db.session import get_db
from app.schemas.auth import AuthUser
from app.schemas.pagination import PageResult
from app.schemas.test_run import (
    RunLogLevel,
    RunStatus,
    RunTriggerType,
    TestRunCaseRead,
    TestRunCreate,
    TestRunDetailRead,
    TestRunLogCreate,
    TestRunLogRead,
    TestRunRead,
    TestRunStepRead,
)
from app.services.test_run import (
    cancel_test_run,
    create_test_run,
    create_test_run_log,
    get_test_run,
    list_test_run_cases,
    list_test_run_logs,
    list_test_run_steps,
    list_test_runs,
    retry_test_run,
)
from app.workers.run_tasks import enqueue_test_run

router = APIRouter(prefix="/projects/{project_id}/runs")


@router.get("", response_model=ApiResponse[PageResult[TestRunRead]])
async def list_test_runs_api(
    project_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    suite_id: Optional[UUID] = None,
    environment_id: Optional[UUID] = None,
    status_filter: Annotated[Optional[RunStatus], Query(alias="status")] = None,
    trigger_type: Optional[RunTriggerType] = None,
    keyword: Annotated[Optional[str], Query(max_length=128)] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ApiResponse[PageResult[TestRunRead]]:
    items, total = await list_test_runs(
        db,
        project_id,
        suite_id=suite_id,
        environment_id=environment_id,
        status=status_filter,
        trigger_type=trigger_type,
        keyword=keyword,
        page=page,
        page_size=page_size,
    )
    return success(
        PageResult[TestRunRead](
            items=[TestRunRead.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
        ),
    )


@router.post("", response_model=ApiResponse[TestRunDetailRead], status_code=status.HTTP_201_CREATED)
async def create_test_run_api(
    project_id: UUID,
    payload: TestRunCreate,
    current_user: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestRunDetailRead]:
    run = await create_test_run(db, project_id, payload, current_user)
    enqueue_test_run(run.id)
    return success(TestRunDetailRead.model_validate(run))


@router.patch("/{run_id}/cancel", response_model=ApiResponse[TestRunDetailRead])
async def cancel_test_run_api(
    project_id: UUID,
    run_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestRunDetailRead]:
    run = await cancel_test_run(db, project_id, run_id)
    return success(TestRunDetailRead.model_validate(run))


@router.post(
    "/{run_id}/retry",
    response_model=ApiResponse[TestRunDetailRead],
    status_code=status.HTTP_201_CREATED,
)
async def retry_test_run_api(
    project_id: UUID,
    run_id: UUID,
    current_user: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestRunDetailRead]:
    run = await retry_test_run(db, project_id, run_id, current_user)
    enqueue_test_run(run.id)
    return success(TestRunDetailRead.model_validate(run))


@router.get("/{run_id}", response_model=ApiResponse[TestRunDetailRead])
async def get_test_run_api(
    project_id: UUID,
    run_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestRunDetailRead]:
    run = await get_test_run(db, project_id, run_id)
    return success(TestRunDetailRead.model_validate(run))


@router.get("/{run_id}/cases", response_model=ApiResponse[list[TestRunCaseRead]])
async def list_test_run_cases_api(
    project_id: UUID,
    run_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[list[TestRunCaseRead]]:
    run_cases = await list_test_run_cases(db, project_id, run_id)
    return success([TestRunCaseRead.model_validate(item) for item in run_cases])


@router.get(
    "/{run_id}/cases/{run_case_id}/steps",
    response_model=ApiResponse[list[TestRunStepRead]],
)
async def list_test_run_steps_api(
    project_id: UUID,
    run_id: UUID,
    run_case_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[list[TestRunStepRead]]:
    run_steps = await list_test_run_steps(db, project_id, run_id, run_case_id)
    return success([TestRunStepRead.model_validate(item) for item in run_steps])


@router.get("/{run_id}/logs", response_model=ApiResponse[list[TestRunLogRead]])
async def list_test_run_logs_api(
    project_id: UUID,
    run_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    level: Optional[RunLogLevel] = None,
    after_id: Optional[UUID] = None,
    after_created_at: Optional[datetime] = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> ApiResponse[list[TestRunLogRead]]:
    logs = await list_test_run_logs(
        db,
        project_id,
        run_id,
        level=level,
        after_id=after_id,
        after_created_at=after_created_at,
        limit=limit,
    )
    return success([TestRunLogRead.model_validate(item) for item in logs])


@router.post(
    "/{run_id}/logs",
    response_model=ApiResponse[TestRunLogRead],
    status_code=status.HTTP_201_CREATED,
)
async def create_test_run_log_api(
    project_id: UUID,
    run_id: UUID,
    payload: TestRunLogCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestRunLogRead]:
    log = await create_test_run_log(
        db,
        project_id,
        run_id,
        level=payload.level,
        message=payload.message,
        context=payload.context,
    )
    return success(TestRunLogRead.model_validate(log))
