from datetime import datetime
from typing import Optional
from uuid import UUID

import httpx
from sqlalchemy import Select, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.core.exceptions import AppException
from app.core.security import get_password_hash
from app.models.environment import Environment, EnvironmentVariable
from app.models.test_case import TestCaseStep, TestCaseVariable
from app.models.test_run import TestRun, TestRunCase, TestRunLog, TestRunStep
from app.models.test_suite import TestSuite, TestSuiteCase
from app.models.user import UserAccount
from app.schemas.auth import AuthUser
from app.schemas.test_run import RunLogLevel, RunStatus, RunTriggerType, TestRunCreate
from app.services.environment import get_environment
from app.services.project import get_project
from app.services.test_suite import get_test_suite
from app.test_engine.api_runner import execute_api_step, normalize_variable_value

ACTIVE_RUN_STATUSES = {"pending", "running"}
TERMINAL_RUN_STATUSES = {"passed", "failed", "canceled"}


def calculate_duration_ms(started_at: Optional[datetime], finished_at: datetime) -> int:
    if started_at is None:
        return 0
    return max(0, int((finished_at - started_at.replace(tzinfo=None)).total_seconds() * 1000))


def _active_run_query(project_id: UUID) -> Select[tuple[TestRun]]:
    return select(TestRun).where(TestRun.project_id == project_id)


async def resolve_run_creator(db: AsyncSession, current_user: AuthUser) -> UserAccount:
    user = await db.scalar(select(UserAccount).where(UserAccount.username == current_user.username))
    if user is not None:
        return user

    user = UserAccount(
        username=current_user.username,
        display_name=current_user.display_name,
        email=current_user.email,
        password_hash=get_password_hash(settings.dev_admin_password),
        status="active",
        is_superuser="admin" in current_user.roles or "*" in current_user.permissions,
    )
    db.add(user)
    await db.flush()
    return user


async def ensure_run_relations(
    db: AsyncSession,
    project_id: UUID,
    suite_id: UUID,
    environment_id: UUID,
) -> tuple[TestSuite, Environment]:
    await get_project(db, project_id)
    suite = await get_test_suite(db, project_id, suite_id)
    environment = await get_environment(db, project_id, environment_id)

    if suite.status != "active":
        raise AppException("test suite is not active", code=40008, status_code=400)
    if environment.status == "disabled":
        raise AppException("environment is disabled", code=40009, status_code=400)

    return suite, environment


async def generate_run_no(db: AsyncSession) -> str:
    today = datetime.utcnow().strftime("%Y%m%d")
    prefix = f"RUN-{today}-"
    count = await db.scalar(
        select(func.count()).select_from(TestRun).where(TestRun.run_no.ilike(f"{prefix}%")),
    )
    return f"{prefix}{int(count or 0) + 1:04d}"


async def list_test_runs(
    db: AsyncSession,
    project_id: UUID,
    *,
    suite_id: Optional[UUID] = None,
    environment_id: Optional[UUID] = None,
    status: Optional[RunStatus] = None,
    trigger_type: Optional[RunTriggerType] = None,
    keyword: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[TestRun], int]:
    await get_project(db, project_id)
    query = _active_run_query(project_id)

    if suite_id:
        query = query.where(TestRun.suite_id == suite_id)
    if environment_id:
        query = query.where(TestRun.environment_id == environment_id)
    if status:
        query = query.where(TestRun.status == status.value)
    if trigger_type:
        query = query.where(TestRun.trigger_type == trigger_type.value)
    if keyword:
        pattern = f"%{keyword}%"
        query = query.join(TestSuite).where(
            or_(TestRun.run_no.ilike(pattern), TestSuite.name.ilike(pattern)),
        )

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    result = await db.scalars(
        query.order_by(TestRun.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size),
    )
    return list(result), int(total or 0)


async def get_test_run(db: AsyncSession, project_id: UUID, run_id: UUID) -> TestRun:
    run = await db.scalar(
        select(TestRun)
        .options(
            selectinload(TestRun.cases).selectinload(TestRunCase.steps),
            selectinload(TestRun.logs),
        )
        .execution_options(populate_existing=True)
        .where(TestRun.id == run_id, TestRun.project_id == project_id),
    )
    if run is None:
        raise AppException("test run not found", code=40417, status_code=404)
    run.cases.sort(key=lambda item: item.case_name)
    run.logs.sort(key=lambda item: item.created_at)
    return run


async def get_test_run_by_id(db: AsyncSession, run_id: UUID) -> TestRun:
    run = await db.scalar(
        select(TestRun)
        .options(
            selectinload(TestRun.cases).selectinload(TestRunCase.steps),
            selectinload(TestRun.logs),
        )
        .execution_options(populate_existing=True)
        .where(TestRun.id == run_id),
    )
    if run is None:
        raise AppException("test run not found", code=40417, status_code=404)
    run.cases.sort(key=lambda item: item.case_name)
    run.logs.sort(key=lambda item: item.created_at)
    return run


async def list_enabled_suite_cases(
    db: AsyncSession,
    suite_id: UUID,
) -> list[TestSuiteCase]:
    result = await db.scalars(
        select(TestSuiteCase)
        .options(selectinload(TestSuiteCase.case))
        .where(
            TestSuiteCase.suite_id == suite_id,
            TestSuiteCase.enabled.is_(True),
            TestSuiteCase.deleted_at.is_(None),
        )
        .order_by(TestSuiteCase.run_order.asc(), TestSuiteCase.created_at.asc()),
    )
    suite_cases = list(result)
    return [suite_case for suite_case in suite_cases if suite_case.case is not None]


async def get_active_test_run(
    db: AsyncSession,
    project_id: UUID,
    suite_id: UUID,
    environment_id: UUID,
) -> Optional[TestRun]:
    return await db.scalar(
        select(TestRun)
        .where(
            TestRun.project_id == project_id,
            TestRun.suite_id == suite_id,
            TestRun.environment_id == environment_id,
            TestRun.status.in_(ACTIVE_RUN_STATUSES),
        )
        .order_by(TestRun.created_at.desc()),
    )


async def create_test_run(
    db: AsyncSession,
    project_id: UUID,
    payload: TestRunCreate,
    current_user: AuthUser,
) -> TestRun:
    await ensure_run_relations(db, project_id, payload.suite_id, payload.environment_id)
    active_run = await get_active_test_run(db, project_id, payload.suite_id, payload.environment_id)
    if active_run is not None:
        raise AppException("test suite is already running", code=40011, status_code=409)

    suite_cases = await list_enabled_suite_cases(db, payload.suite_id)
    if not suite_cases:
        raise AppException("test suite has no enabled cases", code=40010, status_code=400)

    creator = await resolve_run_creator(db, current_user)
    run = TestRun(
        run_no=await generate_run_no(db),
        project_id=project_id,
        suite_id=payload.suite_id,
        environment_id=payload.environment_id,
        trigger_type=payload.trigger_type.value,
        status="pending",
        total_count=len(suite_cases),
        created_by=creator.id,
    )
    db.add(run)
    await db.flush()

    for suite_case in suite_cases:
        db.add(
            TestRunCase(
                run_id=run.id,
                case_id=suite_case.case_id,
                case_name=suite_case.case.name,
                status="pending",
            ),
        )

    db.add(
        TestRunLog(
            run_id=run.id,
            level="info",
            message="test run created",
            context={
                "suite_id": str(payload.suite_id),
                "environment_id": str(payload.environment_id),
                "trigger_type": payload.trigger_type.value,
            },
        ),
    )
    await db.commit()
    return await get_test_run(db, project_id, run.id)


async def list_test_run_cases(
    db: AsyncSession,
    project_id: UUID,
    run_id: UUID,
) -> list[TestRunCase]:
    await get_test_run(db, project_id, run_id)
    result = await db.scalars(
        select(TestRunCase)
        .where(TestRunCase.run_id == run_id)
        .order_by(TestRunCase.case_name.asc()),
    )
    return list(result)


async def get_test_run_case(
    db: AsyncSession,
    project_id: UUID,
    run_id: UUID,
    run_case_id: UUID,
) -> TestRunCase:
    await get_test_run(db, project_id, run_id)
    run_case = await db.scalar(
        select(TestRunCase)
        .options(selectinload(TestRunCase.steps))
        .where(TestRunCase.id == run_case_id, TestRunCase.run_id == run_id),
    )
    if run_case is None:
        raise AppException("test run case not found", code=40418, status_code=404)
    return run_case


async def list_test_run_steps(
    db: AsyncSession,
    project_id: UUID,
    run_id: UUID,
    run_case_id: UUID,
) -> list[TestRunStep]:
    run_case = await get_test_run_case(db, project_id, run_id, run_case_id)
    result = await db.scalars(
        select(TestRunStep)
        .where(TestRunStep.run_case_id == run_case.id)
        .order_by(TestRunStep.created_at.asc()),
    )
    return list(result)


async def list_test_run_logs(
    db: AsyncSession,
    project_id: UUID,
    run_id: UUID,
    *,
    level: Optional[RunLogLevel] = None,
    after_id: Optional[UUID] = None,
    after_created_at: Optional[datetime] = None,
    limit: int = 100,
) -> list[TestRunLog]:
    await get_test_run(db, project_id, run_id)
    query = select(TestRunLog).where(TestRunLog.run_id == run_id)

    if level:
        query = query.where(TestRunLog.level == level.value)
    if after_created_at:
        query = query.where(TestRunLog.created_at >= after_created_at)
    elif after_id:
        cursor = await db.get(TestRunLog, after_id)
        if cursor is not None and cursor.run_id == run_id:
            query = query.where(TestRunLog.created_at > cursor.created_at)

    result = await db.scalars(query.order_by(TestRunLog.created_at.asc()).limit(limit))
    return list(result)


async def create_test_run_log(
    db: AsyncSession,
    project_id: UUID,
    run_id: UUID,
    *,
    level: RunLogLevel,
    message: str,
    context: dict[str, object],
) -> TestRunLog:
    await get_test_run(db, project_id, run_id)
    log = TestRunLog(run_id=run_id, level=level.value, message=message, context=context)
    db.add(log)
    await db.commit()
    await db.refresh(log)
    return log


async def cancel_test_run(db: AsyncSession, project_id: UUID, run_id: UUID) -> TestRun:
    run = await get_test_run(db, project_id, run_id)
    if run.status == "canceled":
        return run
    if run.status in {"passed", "failed"}:
        raise AppException("test run already finished", code=40012, status_code=400)

    now = datetime.utcnow()
    run.status = "canceled"
    run.finished_at = now
    run.duration_ms = calculate_duration_ms(run.started_at, now)
    await db.execute(
        update(TestRunCase)
        .where(TestRunCase.run_id == run.id, TestRunCase.status.in_(ACTIVE_RUN_STATUSES))
        .values(status="skipped", finished_at=now, error_message="test run canceled"),
    )
    passed_count = await db.scalar(
        select(func.count()).select_from(TestRunCase).where(
            TestRunCase.run_id == run.id,
            TestRunCase.status == "passed",
        ),
    )
    failed_count = await db.scalar(
        select(func.count()).select_from(TestRunCase).where(
            TestRunCase.run_id == run.id,
            TestRunCase.status == "failed",
        ),
    )
    skipped_count = await db.scalar(
        select(func.count()).select_from(TestRunCase).where(
            TestRunCase.run_id == run.id,
            TestRunCase.status == "skipped",
        ),
    )
    run.passed_count = int(passed_count or 0)
    run.failed_count = int(failed_count or 0)
    run.skipped_count = int(skipped_count or 0)
    await append_test_run_log(
        db,
        run.id,
        level="warning",
        message="test run canceled",
        context={},
    )
    await db.commit()
    return await get_test_run(db, project_id, run.id)


async def retry_test_run(
    db: AsyncSession,
    project_id: UUID,
    run_id: UUID,
    current_user: AuthUser,
) -> TestRun:
    source_run = await get_test_run(db, project_id, run_id)
    if source_run.status in ACTIVE_RUN_STATUSES:
        raise AppException("test run is still active", code=40013, status_code=400)

    retry_run = await create_test_run(
        db,
        project_id,
        TestRunCreate(
            suite_id=source_run.suite_id,
            environment_id=source_run.environment_id,
            trigger_type=RunTriggerType.manual,
        ),
        current_user,
    )
    await append_test_run_log(
        db,
        retry_run.id,
        level="info",
        message="test run retried",
        context={
            "source_run_id": str(source_run.id),
            "source_run_no": source_run.run_no,
            "source_status": source_run.status,
        },
    )
    await db.commit()
    return await get_test_run(db, project_id, retry_run.id)


async def append_test_run_log(
    db: AsyncSession,
    run_id: UUID,
    *,
    level: str,
    message: str,
    context: Optional[dict[str, object]] = None,
) -> TestRunLog:
    log = TestRunLog(
        run_id=run_id,
        level=level,
        message=message,
        context=context or {},
    )
    db.add(log)
    await db.flush()
    return log


async def is_test_run_canceled(db: AsyncSession, run_id: UUID) -> bool:
    status = await db.scalar(
        select(TestRun.status)
        .execution_options(populate_existing=True)
        .where(TestRun.id == run_id),
    )
    return status == "canceled"


async def mark_test_run_running(db: AsyncSession, run_id: UUID) -> TestRun:
    run = await get_test_run_by_id(db, run_id)
    if run.status in TERMINAL_RUN_STATUSES:
        await append_test_run_log(
            db,
            run.id,
            level="warning",
            message="test run already finished",
            context={"status": run.status},
        )
        await db.commit()
        return run

    now = datetime.utcnow()
    run.status = "running"
    run.started_at = run.started_at or now
    await db.execute(
        update(TestRunCase)
        .where(TestRunCase.run_id == run.id, TestRunCase.status == "pending")
        .values(status="running", started_at=now),
    )
    await append_test_run_log(db, run.id, level="info", message="test run started")
    await db.commit()
    return await get_test_run_by_id(db, run.id)


async def mark_test_run_passed(db: AsyncSession, run_id: UUID) -> TestRun:
    run = await get_test_run_by_id(db, run_id)
    now = datetime.utcnow()
    duration_ms = calculate_duration_ms(run.started_at, now)

    await db.execute(
        update(TestRunCase)
        .where(TestRunCase.run_id == run.id, TestRunCase.status.in_(["pending", "running"]))
        .values(status="passed", finished_at=now, duration_ms=0),
    )
    run.status = "passed"
    run.passed_count = run.total_count
    run.failed_count = 0
    run.skipped_count = 0
    run.duration_ms = duration_ms
    run.finished_at = now
    await append_test_run_log(
        db,
        run.id,
        level="info",
        message="test run finished",
        context={"status": "passed", "total_count": run.total_count},
    )
    await db.commit()
    return await get_test_run_by_id(db, run.id)


async def finish_test_run_from_cases(db: AsyncSession, run_id: UUID) -> TestRun:
    run = await get_test_run_by_id(db, run_id)
    if run.status == "canceled":
        return run

    now = datetime.utcnow()
    passed_count = await db.scalar(
        select(func.count()).select_from(TestRunCase).where(
            TestRunCase.run_id == run.id,
            TestRunCase.status == "passed",
        ),
    )
    failed_count = await db.scalar(
        select(func.count()).select_from(TestRunCase).where(
            TestRunCase.run_id == run.id,
            TestRunCase.status == "failed",
        ),
    )
    skipped_count = await db.scalar(
        select(func.count()).select_from(TestRunCase).where(
            TestRunCase.run_id == run.id,
            TestRunCase.status == "skipped",
        ),
    )

    run.passed_count = int(passed_count or 0)
    run.failed_count = int(failed_count or 0)
    run.skipped_count = int(skipped_count or 0)
    run.status = "failed" if run.failed_count > 0 else "passed"
    run.duration_ms = calculate_duration_ms(run.started_at, now)
    run.finished_at = now
    await append_test_run_log(
        db,
        run.id,
        level="info" if run.status == "passed" else "error",
        message="test run finished",
        context={
            "status": run.status,
            "passed_count": run.passed_count,
            "failed_count": run.failed_count,
            "skipped_count": run.skipped_count,
        },
    )
    await db.commit()
    return await get_test_run_by_id(db, run.id)


async def mark_test_run_failed(
    db: AsyncSession,
    run_id: UUID,
    *,
    error_message: str,
) -> TestRun:
    run = await get_test_run_by_id(db, run_id)
    if run.status in TERMINAL_RUN_STATUSES:
        return run

    now = datetime.utcnow()
    duration_ms = calculate_duration_ms(run.started_at, now)

    failed_case = next(
        (
            item
            for item in sorted(run.cases, key=lambda case: case.case_name)
            if item.status == "running"
        ),
        None,
    )
    if failed_case is not None:
        failed_case.status = "failed"
        failed_case.error_message = error_message
        failed_case.finished_at = now

    unfinished_query = TestRunCase.run_id == run.id
    if failed_case is not None:
        unfinished_query = unfinished_query & (TestRunCase.id != failed_case.id)

    await db.execute(
        update(TestRunCase)
        .where(unfinished_query, TestRunCase.status.in_(["pending", "running"]))
        .values(status="skipped", finished_at=now),
    )
    passed_count = await db.scalar(
        select(func.count()).select_from(TestRunCase).where(
            TestRunCase.run_id == run.id,
            TestRunCase.status == "passed",
        ),
    )
    skipped_count = await db.scalar(
        select(func.count()).select_from(TestRunCase).where(
            TestRunCase.run_id == run.id,
            TestRunCase.status == "skipped",
        ),
    )
    run.status = "failed"
    run.passed_count = int(passed_count or 0)
    run.failed_count = 1 if failed_case is not None else 0
    run.skipped_count = int(skipped_count or 0)
    run.duration_ms = duration_ms
    run.finished_at = now
    await append_test_run_log(
        db,
        run.id,
        level="error",
        message="test run failed",
        context={"error_message": error_message},
    )
    await db.commit()
    return await get_test_run_by_id(db, run.id)


async def execute_test_run(
    db: AsyncSession,
    run_id: UUID,
    *,
    client: Optional[httpx.AsyncClient] = None,
) -> TestRun:
    try:
        running_run = await mark_test_run_running(db, run_id)
        if running_run.status in TERMINAL_RUN_STATUSES:
            return running_run
        return await execute_api_test_run(db, run_id, client=client)
    except Exception as exc:
        await db.rollback()
        return await mark_test_run_failed(db, run_id, error_message=str(exc))


async def collect_environment_variables(db: AsyncSession, environment_id: UUID) -> dict[str, str]:
    result = await db.scalars(
        select(EnvironmentVariable).where(
            EnvironmentVariable.environment_id == environment_id,
            EnvironmentVariable.deleted_at.is_(None),
        ),
    )
    return {item.key: item.value for item in result}


async def collect_case_variables(db: AsyncSession, case_id: UUID) -> dict[str, str]:
    result = await db.scalars(
        select(TestCaseVariable).where(
            TestCaseVariable.case_id == case_id,
            TestCaseVariable.deleted_at.is_(None),
        ),
    )
    variables: dict[str, str] = {}
    for variable in result:
        variables[variable.key] = normalize_variable_value(variable.value)
    return variables


async def list_case_steps(db: AsyncSession, case_id: UUID) -> list[TestCaseStep]:
    result = await db.scalars(
        select(TestCaseStep)
        .where(TestCaseStep.case_id == case_id, TestCaseStep.deleted_at.is_(None))
        .order_by(TestCaseStep.step_order.asc(), TestCaseStep.created_at.asc()),
    )
    return list(result)


async def execute_run_case(
    db: AsyncSession,
    run: TestRun,
    run_case: TestRunCase,
    *,
    environment: Environment,
    environment_variables: dict[str, str],
    client: httpx.AsyncClient,
) -> None:
    if await is_test_run_canceled(db, run.id):
        return

    started_at = datetime.utcnow()
    run_case.status = "running"
    run_case.started_at = run_case.started_at or started_at
    await append_test_run_log(
        db,
        run.id,
        level="info",
        message="test case started",
        context={"run_case_id": str(run_case.id), "case_name": run_case.case_name},
    )
    await db.flush()

    variables = dict(environment_variables)
    variables.update(await collect_case_variables(db, run_case.case_id))
    steps = await list_case_steps(db, run_case.case_id)

    if not steps:
        run_case.status = "skipped"
        run_case.error_message = "test case has no steps"
        run_case.finished_at = datetime.utcnow()
        await append_test_run_log(
            db,
            run.id,
            level="warning",
            message="test case skipped",
            context={"run_case_id": str(run_case.id), "reason": run_case.error_message},
        )
        return

    for step in steps:
        if await is_test_run_canceled(db, run.id):
            finished_at = datetime.utcnow()
            run_case.status = "skipped"
            run_case.error_message = "test run canceled"
            run_case.finished_at = finished_at
            run_case.duration_ms = calculate_duration_ms(started_at, finished_at)
            await append_test_run_log(
                db,
                run.id,
                level="warning",
                message="test case skipped",
                context={"run_case_id": str(run_case.id), "reason": "test run canceled"},
            )
            return

        if step.step_type != "api":
            run_step = TestRunStep(
                run_case_id=run_case.id,
                step_id=step.id,
                step_name=step.name,
                status="skipped",
                request_snapshot={},
                response_snapshot={},
                error_message=f"unsupported step type: {step.step_type}",
            )
            db.add(run_step)
            continue

        result, extracted = await execute_api_step(
            client=client,
            base_url=environment.base_url,
            config=step.config,
            assertion=step.assertion,
            variables=variables,
        )
        db.add(
            TestRunStep(
                run_case_id=run_case.id,
                step_id=step.id,
                step_name=step.name,
                status=result.status,
                request_snapshot=result.request_snapshot,
                response_snapshot=result.response_snapshot,
                error_message=result.error_message,
                duration_ms=result.duration_ms,
            ),
        )
        if result.status == "failed":
            finished_at = datetime.utcnow()
            run_case.status = "failed"
            run_case.error_message = result.error_message
            run_case.finished_at = finished_at
            run_case.duration_ms = calculate_duration_ms(started_at, finished_at)
            await append_test_run_log(
                db,
                run.id,
                level="error",
                message="test case failed",
                context={
                    "run_case_id": str(run_case.id),
                    "case_name": run_case.case_name,
                    "step_name": step.name,
                    "error_message": result.error_message,
                },
            )
            return
        variables.update(extracted)

    finished_at = datetime.utcnow()
    run_case.status = "passed"
    run_case.finished_at = finished_at
    run_case.duration_ms = calculate_duration_ms(started_at, finished_at)
    await append_test_run_log(
        db,
        run.id,
        level="info",
        message="test case passed",
        context={"run_case_id": str(run_case.id), "case_name": run_case.case_name},
    )


async def execute_api_test_run(
    db: AsyncSession,
    run_id: UUID,
    *,
    client: Optional[httpx.AsyncClient] = None,
) -> TestRun:
    run = await get_test_run_by_id(db, run_id)
    environment = await get_environment(db, run.project_id, run.environment_id)
    environment_variables = await collect_environment_variables(db, run.environment_id)

    if client is None:
        async with httpx.AsyncClient() as owned_client:
            for run_case in run.cases:
                if await is_test_run_canceled(db, run_id):
                    return await get_test_run_by_id(db, run_id)
                await execute_run_case(
                    db,
                    run,
                    run_case,
                    environment=environment,
                    environment_variables=environment_variables,
                    client=owned_client,
                )
                await db.flush()
    else:
        for run_case in run.cases:
            if await is_test_run_canceled(db, run_id):
                return await get_test_run_by_id(db, run_id)
            await execute_run_case(
                db,
                run,
                run_case,
                environment=environment,
                environment_variables=environment_variables,
                client=client,
            )
            await db.flush()

    if await is_test_run_canceled(db, run_id):
        return await get_test_run_by_id(db, run_id)

    return await finish_test_run_from_cases(db, run_id)
