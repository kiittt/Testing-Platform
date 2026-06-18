from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.response import ApiResponse, success
from app.db.session import get_db
from app.schemas.auth import AuthUser
from app.schemas.pagination import PageResult
from app.schemas.test_case import (
    CasePriority,
    CaseStatus,
    CaseType,
    TestCaseCreate,
    TestCaseRead,
    TestCaseStatusUpdate,
    TestCaseStepCreate,
    TestCaseStepRead,
    TestCaseStepUpdate,
    TestCaseUpdate,
    TestCaseVariableCreate,
    TestCaseVariableRead,
    TestCaseVariableUpdate,
)
from app.services.test_case import (
    create_test_case,
    create_test_case_step,
    create_test_case_variable,
    delete_test_case,
    delete_test_case_step,
    delete_test_case_variable,
    get_test_case,
    get_test_case_step,
    get_test_case_variable,
    list_test_case_steps,
    list_test_case_variables,
    list_test_cases,
    update_test_case,
    update_test_case_status,
    update_test_case_step,
    update_test_case_variable,
)

router = APIRouter(prefix="/projects/{project_id}/cases")


@router.get("", response_model=ApiResponse[PageResult[TestCaseRead]])
async def list_test_cases_api(
    project_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    keyword: Annotated[Optional[str], Query(max_length=128)] = None,
    module_id: Optional[UUID] = None,
    case_type: Optional[CaseType] = None,
    priority: Optional[CasePriority] = None,
    status_filter: Annotated[Optional[CaseStatus], Query(alias="status")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ApiResponse[PageResult[TestCaseRead]]:
    items, total = await list_test_cases(
        db,
        project_id,
        keyword=keyword,
        module_id=module_id,
        case_type=case_type,
        priority=priority,
        status=status_filter,
        page=page,
        page_size=page_size,
    )
    return success(
        PageResult[TestCaseRead](
            items=[TestCaseRead.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
        ),
    )


@router.post("", response_model=ApiResponse[TestCaseRead], status_code=status.HTTP_201_CREATED)
async def create_test_case_api(
    project_id: UUID,
    payload: TestCaseCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestCaseRead]:
    test_case = await create_test_case(db, project_id, payload)
    return success(TestCaseRead.model_validate(test_case))


@router.get("/{case_id}", response_model=ApiResponse[TestCaseRead])
async def get_test_case_api(
    project_id: UUID,
    case_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestCaseRead]:
    test_case = await get_test_case(db, project_id, case_id)
    return success(TestCaseRead.model_validate(test_case))


@router.put("/{case_id}", response_model=ApiResponse[TestCaseRead])
async def update_test_case_api(
    project_id: UUID,
    case_id: UUID,
    payload: TestCaseUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestCaseRead]:
    test_case = await update_test_case(db, project_id, case_id, payload)
    return success(TestCaseRead.model_validate(test_case))


@router.patch("/{case_id}/status", response_model=ApiResponse[TestCaseRead])
async def update_test_case_status_api(
    project_id: UUID,
    case_id: UUID,
    payload: TestCaseStatusUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestCaseRead]:
    test_case = await update_test_case_status(db, project_id, case_id, payload.status)
    return success(TestCaseRead.model_validate(test_case))


@router.delete("/{case_id}", response_model=ApiResponse[None])
async def delete_test_case_api(
    project_id: UUID,
    case_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_test_case(db, project_id, case_id)
    return success(None)


@router.get("/{case_id}/steps", response_model=ApiResponse[list[TestCaseStepRead]])
async def list_test_case_steps_api(
    project_id: UUID,
    case_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[list[TestCaseStepRead]]:
    steps = await list_test_case_steps(db, project_id, case_id)
    return success([TestCaseStepRead.model_validate(step) for step in steps])


@router.post(
    "/{case_id}/steps",
    response_model=ApiResponse[TestCaseStepRead],
    status_code=status.HTTP_201_CREATED,
)
async def create_test_case_step_api(
    project_id: UUID,
    case_id: UUID,
    payload: TestCaseStepCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestCaseStepRead]:
    step = await create_test_case_step(db, project_id, case_id, payload)
    return success(TestCaseStepRead.model_validate(step))


@router.get("/{case_id}/steps/{step_id}", response_model=ApiResponse[TestCaseStepRead])
async def get_test_case_step_api(
    project_id: UUID,
    case_id: UUID,
    step_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestCaseStepRead]:
    step = await get_test_case_step(db, project_id, case_id, step_id)
    return success(TestCaseStepRead.model_validate(step))


@router.put("/{case_id}/steps/{step_id}", response_model=ApiResponse[TestCaseStepRead])
async def update_test_case_step_api(
    project_id: UUID,
    case_id: UUID,
    step_id: UUID,
    payload: TestCaseStepUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestCaseStepRead]:
    step = await update_test_case_step(db, project_id, case_id, step_id, payload)
    return success(TestCaseStepRead.model_validate(step))


@router.delete("/{case_id}/steps/{step_id}", response_model=ApiResponse[None])
async def delete_test_case_step_api(
    project_id: UUID,
    case_id: UUID,
    step_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_test_case_step(db, project_id, case_id, step_id)
    return success(None)


@router.get("/{case_id}/variables", response_model=ApiResponse[list[TestCaseVariableRead]])
async def list_test_case_variables_api(
    project_id: UUID,
    case_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[list[TestCaseVariableRead]]:
    variables = await list_test_case_variables(db, project_id, case_id)
    return success([TestCaseVariableRead.model_validate(variable) for variable in variables])


@router.post(
    "/{case_id}/variables",
    response_model=ApiResponse[TestCaseVariableRead],
    status_code=status.HTTP_201_CREATED,
)
async def create_test_case_variable_api(
    project_id: UUID,
    case_id: UUID,
    payload: TestCaseVariableCreate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestCaseVariableRead]:
    variable = await create_test_case_variable(db, project_id, case_id, payload)
    return success(TestCaseVariableRead.model_validate(variable))


@router.get("/{case_id}/variables/{variable_id}", response_model=ApiResponse[TestCaseVariableRead])
async def get_test_case_variable_api(
    project_id: UUID,
    case_id: UUID,
    variable_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestCaseVariableRead]:
    variable = await get_test_case_variable(db, project_id, case_id, variable_id)
    return success(TestCaseVariableRead.model_validate(variable))


@router.put("/{case_id}/variables/{variable_id}", response_model=ApiResponse[TestCaseVariableRead])
async def update_test_case_variable_api(
    project_id: UUID,
    case_id: UUID,
    variable_id: UUID,
    payload: TestCaseVariableUpdate,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[TestCaseVariableRead]:
    variable = await update_test_case_variable(db, project_id, case_id, variable_id, payload)
    return success(TestCaseVariableRead.model_validate(variable))


@router.delete("/{case_id}/variables/{variable_id}", response_model=ApiResponse[None])
async def delete_test_case_variable_api(
    project_id: UUID,
    case_id: UUID,
    variable_id: UUID,
    _: Annotated[AuthUser, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ApiResponse[None]:
    await delete_test_case_variable(db, project_id, case_id, variable_id)
    return success(None)
