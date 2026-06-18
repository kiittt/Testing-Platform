from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.models.test_case import TestCase, TestCaseStep, TestCaseVariable
from app.models.user import UserAccount
from app.schemas.test_case import (
    CasePriority,
    CaseStatus,
    CaseType,
    TestCaseCreate,
    TestCaseStepCreate,
    TestCaseStepUpdate,
    TestCaseUpdate,
    TestCaseVariableCreate,
    TestCaseVariableUpdate,
)
from app.services.project import get_project, get_project_module


def _active_case_query(project_id: UUID) -> Select[tuple[TestCase]]:
    return select(TestCase).where(
        TestCase.project_id == project_id,
        TestCase.deleted_at.is_(None),
    )


async def validate_case_relations(
    db: AsyncSession,
    project_id: UUID,
    *,
    module_id: Optional[UUID] = None,
    owner_id: Optional[UUID] = None,
) -> None:
    await get_project(db, project_id)

    if module_id is not None:
        await get_project_module(db, project_id, module_id)

    if owner_id is not None:
        user = await db.get(UserAccount, owner_id)
        if user is None or user.deleted_at is not None:
            raise AppException("case owner not found", code=40407, status_code=404)


async def list_test_cases(
    db: AsyncSession,
    project_id: UUID,
    *,
    keyword: Optional[str] = None,
    module_id: Optional[UUID] = None,
    case_type: Optional[CaseType] = None,
    priority: Optional[CasePriority] = None,
    status: Optional[CaseStatus] = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[TestCase], int]:
    await get_project(db, project_id)
    query = _active_case_query(project_id)

    if keyword:
        pattern = f"%{keyword}%"
        query = query.where(or_(TestCase.name.ilike(pattern), TestCase.description.ilike(pattern)))

    if module_id is not None:
        query = query.where(TestCase.module_id == module_id)

    if case_type:
        query = query.where(TestCase.case_type == case_type.value)

    if priority:
        query = query.where(TestCase.priority == priority.value)

    if status:
        query = query.where(TestCase.status == status.value)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    result = await db.scalars(
        query.order_by(TestCase.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size),
    )
    return list(result), int(total or 0)


async def get_test_case(db: AsyncSession, project_id: UUID, case_id: UUID) -> TestCase:
    test_case = await db.get(TestCase, case_id)
    if test_case is None or test_case.project_id != project_id or test_case.deleted_at is not None:
        raise AppException("test case not found", code=40408, status_code=404)
    return test_case


async def create_test_case(
    db: AsyncSession,
    project_id: UUID,
    payload: TestCaseCreate,
) -> TestCase:
    await validate_case_relations(
        db,
        project_id,
        module_id=payload.module_id,
        owner_id=payload.owner_id,
    )

    test_case = TestCase(
        project_id=project_id,
        module_id=payload.module_id,
        name=payload.name,
        case_type=payload.case_type.value,
        priority=payload.priority.value,
        status=payload.status.value,
        owner_id=payload.owner_id,
        tags=payload.tags,
        description=payload.description,
    )
    db.add(test_case)
    await db.commit()
    await db.refresh(test_case)
    return test_case


async def update_test_case(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
    payload: TestCaseUpdate,
) -> TestCase:
    test_case = await get_test_case(db, project_id, case_id)
    updates = payload.model_dump(exclude_unset=True)

    if "module_id" in updates or "owner_id" in updates:
        await validate_case_relations(
            db,
            project_id,
            module_id=updates.get("module_id"),
            owner_id=updates.get("owner_id"),
        )

    for field, value in updates.items():
        if field in {"case_type", "priority", "status"} and value is not None:
            value = value.value
        setattr(test_case, field, value)

    await db.commit()
    await db.refresh(test_case)
    return test_case


async def update_test_case_status(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
    status: CaseStatus,
) -> TestCase:
    test_case = await get_test_case(db, project_id, case_id)
    test_case.status = status.value
    await db.commit()
    await db.refresh(test_case)
    return test_case


async def delete_test_case(db: AsyncSession, project_id: UUID, case_id: UUID) -> None:
    test_case = await get_test_case(db, project_id, case_id)
    test_case.deleted_at = datetime.utcnow()
    await db.commit()


async def list_test_case_steps(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
) -> list[TestCaseStep]:
    await get_test_case(db, project_id, case_id)
    result = await db.scalars(
        select(TestCaseStep)
        .where(TestCaseStep.case_id == case_id, TestCaseStep.deleted_at.is_(None))
        .order_by(TestCaseStep.step_order.asc(), TestCaseStep.created_at.asc()),
    )
    return list(result)


async def get_test_case_step(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
    step_id: UUID,
) -> TestCaseStep:
    await get_test_case(db, project_id, case_id)
    step = await db.get(TestCaseStep, step_id)
    if step is None or step.case_id != case_id or step.deleted_at is not None:
        raise AppException("test case step not found", code=40409, status_code=404)
    return step


async def create_test_case_step(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
    payload: TestCaseStepCreate,
) -> TestCaseStep:
    await get_test_case(db, project_id, case_id)
    step = TestCaseStep(
        case_id=case_id,
        step_order=payload.step_order,
        step_type=payload.step_type.value,
        name=payload.name,
        config=payload.config,
        assertion=payload.assertion,
    )
    db.add(step)
    await db.commit()
    await db.refresh(step)
    return step


async def update_test_case_step(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
    step_id: UUID,
    payload: TestCaseStepUpdate,
) -> TestCaseStep:
    step = await get_test_case_step(db, project_id, case_id, step_id)
    updates = payload.model_dump(exclude_unset=True)

    for field, value in updates.items():
        if field == "step_type" and value is not None:
            value = value.value
        setattr(step, field, value)

    await db.commit()
    await db.refresh(step)
    return step


async def delete_test_case_step(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
    step_id: UUID,
) -> None:
    step = await get_test_case_step(db, project_id, case_id, step_id)
    step.deleted_at = datetime.utcnow()
    await db.commit()


async def list_test_case_variables(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
) -> list[TestCaseVariable]:
    await get_test_case(db, project_id, case_id)
    result = await db.scalars(
        select(TestCaseVariable)
        .where(TestCaseVariable.case_id == case_id, TestCaseVariable.deleted_at.is_(None))
        .order_by(TestCaseVariable.created_at.desc()),
    )
    return list(result)


async def get_test_case_variable(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
    variable_id: UUID,
) -> TestCaseVariable:
    await get_test_case(db, project_id, case_id)
    variable = await db.get(TestCaseVariable, variable_id)
    if variable is None or variable.case_id != case_id or variable.deleted_at is not None:
        raise AppException("test case variable not found", code=40410, status_code=404)
    return variable


async def ensure_case_variable_key_available(
    db: AsyncSession,
    case_id: UUID,
    key: str,
    *,
    exclude_variable_id: Optional[UUID] = None,
) -> None:
    query = select(TestCaseVariable).where(
        TestCaseVariable.case_id == case_id,
        TestCaseVariable.key == key,
        TestCaseVariable.deleted_at.is_(None),
    )
    if exclude_variable_id:
        query = query.where(TestCaseVariable.id != exclude_variable_id)

    existing = await db.scalar(query)
    if existing is not None:
        raise AppException("test case variable key already exists", code=40906, status_code=409)


async def create_test_case_variable(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
    payload: TestCaseVariableCreate,
) -> TestCaseVariable:
    await get_test_case(db, project_id, case_id)
    await ensure_case_variable_key_available(db, case_id, payload.key)

    variable = TestCaseVariable(
        case_id=case_id,
        key=payload.key,
        value=payload.value,
        source=payload.source.value,
    )
    db.add(variable)
    await db.commit()
    await db.refresh(variable)
    return variable


async def update_test_case_variable(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
    variable_id: UUID,
    payload: TestCaseVariableUpdate,
) -> TestCaseVariable:
    variable = await get_test_case_variable(db, project_id, case_id, variable_id)
    updates = payload.model_dump(exclude_unset=True)

    if "key" in updates:
        await ensure_case_variable_key_available(
            db,
            case_id,
            updates["key"],
            exclude_variable_id=variable.id,
        )

    for field, value in updates.items():
        if field == "source" and value is not None:
            value = value.value
        setattr(variable, field, value)

    await db.commit()
    await db.refresh(variable)
    return variable


async def delete_test_case_variable(
    db: AsyncSession,
    project_id: UUID,
    case_id: UUID,
    variable_id: UUID,
) -> None:
    variable = await get_test_case_variable(db, project_id, case_id, variable_id)
    variable.deleted_at = datetime.utcnow()
    await db.commit()
