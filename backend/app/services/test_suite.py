from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import AppException
from app.models.test_suite import TestSuite, TestSuiteCase
from app.models.user import UserAccount
from app.schemas.test_suite import (
    SuitePriority,
    SuiteStatus,
    SuiteType,
    TestSuiteCaseCreate,
    TestSuiteCaseUpdate,
    TestSuiteCreate,
    TestSuiteUpdate,
)
from app.services.project import get_project
from app.services.test_case import get_test_case


def _active_suite_query(project_id: UUID) -> Select[tuple[TestSuite]]:
    return select(TestSuite).where(
        TestSuite.project_id == project_id,
        TestSuite.deleted_at.is_(None),
    )


async def validate_suite_relations(
    db: AsyncSession,
    project_id: UUID,
    *,
    owner_id: Optional[UUID] = None,
) -> None:
    await get_project(db, project_id)

    if owner_id is not None:
        user = await db.get(UserAccount, owner_id)
        if user is None or user.deleted_at is not None:
            raise AppException("suite owner not found", code=40411, status_code=404)


async def list_test_suites(
    db: AsyncSession,
    project_id: UUID,
    *,
    keyword: Optional[str] = None,
    suite_type: Optional[SuiteType] = None,
    priority: Optional[SuitePriority] = None,
    status: Optional[SuiteStatus] = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[TestSuite], int]:
    await get_project(db, project_id)
    query = _active_suite_query(project_id)

    if keyword:
        pattern = f"%{keyword}%"
        query = query.where(or_(TestSuite.name.ilike(pattern), TestSuite.cron_expr.ilike(pattern)))

    if suite_type:
        query = query.where(TestSuite.suite_type == suite_type.value)

    if priority:
        query = query.where(TestSuite.priority == priority.value)

    if status:
        query = query.where(TestSuite.status == status.value)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    result = await db.scalars(
        query.order_by(TestSuite.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size),
    )
    return list(result), int(total or 0)


async def get_test_suite(db: AsyncSession, project_id: UUID, suite_id: UUID) -> TestSuite:
    suite = await db.get(TestSuite, suite_id)
    if suite is None or suite.project_id != project_id or suite.deleted_at is not None:
        raise AppException("test suite not found", code=40412, status_code=404)
    return suite


async def create_test_suite(
    db: AsyncSession,
    project_id: UUID,
    payload: TestSuiteCreate,
) -> TestSuite:
    await validate_suite_relations(db, project_id, owner_id=payload.owner_id)

    suite = TestSuite(
        project_id=project_id,
        name=payload.name,
        suite_type=payload.suite_type.value,
        priority=payload.priority.value,
        owner_id=payload.owner_id,
        schedule_enabled=payload.schedule_enabled,
        cron_expr=payload.cron_expr,
        status=payload.status.value,
    )
    db.add(suite)
    await db.commit()
    await db.refresh(suite)
    return suite


async def update_test_suite(
    db: AsyncSession,
    project_id: UUID,
    suite_id: UUID,
    payload: TestSuiteUpdate,
) -> TestSuite:
    suite = await get_test_suite(db, project_id, suite_id)
    updates = payload.model_dump(exclude_unset=True)

    if "owner_id" in updates:
        await validate_suite_relations(db, project_id, owner_id=updates["owner_id"])

    for field, value in updates.items():
        if field in {"suite_type", "priority", "status"} and value is not None:
            value = value.value
        setattr(suite, field, value)

    await db.commit()
    await db.refresh(suite)
    return suite


async def update_test_suite_status(
    db: AsyncSession,
    project_id: UUID,
    suite_id: UUID,
    status: SuiteStatus,
) -> TestSuite:
    suite = await get_test_suite(db, project_id, suite_id)
    suite.status = status.value
    await db.commit()
    await db.refresh(suite)
    return suite


async def delete_test_suite(db: AsyncSession, project_id: UUID, suite_id: UUID) -> None:
    suite = await get_test_suite(db, project_id, suite_id)
    suite.deleted_at = datetime.utcnow()
    await db.commit()


async def list_test_suite_cases(
    db: AsyncSession,
    project_id: UUID,
    suite_id: UUID,
) -> list[TestSuiteCase]:
    await get_test_suite(db, project_id, suite_id)
    result = await db.scalars(
        select(TestSuiteCase)
        .options(selectinload(TestSuiteCase.case))
        .where(TestSuiteCase.suite_id == suite_id, TestSuiteCase.deleted_at.is_(None))
        .order_by(TestSuiteCase.run_order.asc(), TestSuiteCase.created_at.asc()),
    )
    return list(result)


async def get_test_suite_case(
    db: AsyncSession,
    project_id: UUID,
    suite_id: UUID,
    suite_case_id: UUID,
) -> TestSuiteCase:
    await get_test_suite(db, project_id, suite_id)
    suite_case = await db.scalar(
        select(TestSuiteCase)
        .options(selectinload(TestSuiteCase.case))
        .where(
            TestSuiteCase.id == suite_case_id,
            TestSuiteCase.suite_id == suite_id,
            TestSuiteCase.deleted_at.is_(None),
        ),
    )
    if suite_case is None:
        raise AppException("test suite case not found", code=40413, status_code=404)
    return suite_case


async def ensure_suite_case_available(
    db: AsyncSession,
    suite_id: UUID,
    case_id: UUID,
) -> None:
    existing = await db.scalar(
        select(TestSuiteCase).where(
            TestSuiteCase.suite_id == suite_id,
            TestSuiteCase.case_id == case_id,
            TestSuiteCase.deleted_at.is_(None),
        ),
    )
    if existing is not None:
        raise AppException("test suite case already exists", code=40907, status_code=409)


async def create_test_suite_case(
    db: AsyncSession,
    project_id: UUID,
    suite_id: UUID,
    payload: TestSuiteCaseCreate,
) -> TestSuiteCase:
    await get_test_suite(db, project_id, suite_id)
    await get_test_case(db, project_id, payload.case_id)
    await ensure_suite_case_available(db, suite_id, payload.case_id)

    suite_case = TestSuiteCase(
        suite_id=suite_id,
        case_id=payload.case_id,
        run_order=payload.run_order,
        enabled=payload.enabled,
    )
    db.add(suite_case)
    await db.commit()
    return await get_test_suite_case(db, project_id, suite_id, suite_case.id)


async def update_test_suite_case(
    db: AsyncSession,
    project_id: UUID,
    suite_id: UUID,
    suite_case_id: UUID,
    payload: TestSuiteCaseUpdate,
) -> TestSuiteCase:
    suite_case = await get_test_suite_case(db, project_id, suite_id, suite_case_id)
    updates = payload.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(suite_case, field, value)

    await db.commit()
    return await get_test_suite_case(db, project_id, suite_id, suite_case_id)


async def delete_test_suite_case(
    db: AsyncSession,
    project_id: UUID,
    suite_id: UUID,
    suite_case_id: UUID,
) -> None:
    suite_case = await get_test_suite_case(db, project_id, suite_id, suite_case_id)
    suite_case.deleted_at = datetime.utcnow()
    await db.commit()
