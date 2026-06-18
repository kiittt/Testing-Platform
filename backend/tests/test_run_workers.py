from collections.abc import AsyncGenerator, Generator
from uuid import UUID

import anyio
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.api.deps import get_current_user
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.schemas.auth import AuthUser
from app.services.test_run import execute_test_run, mark_test_run_failed, mark_test_run_running
from app.workers.run_tasks import enqueue_test_run, execute_test_run_job


@pytest.fixture()
def session_factory() -> Generator[async_sessionmaker[AsyncSession], None, None]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def create_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    async def drop_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()

    anyio.run(create_tables)
    yield factory
    anyio.run(drop_tables)


@pytest.fixture()
def client(
    session_factory: async_sessionmaker[AsyncSession],
    monkeypatch: pytest.MonkeyPatch,
) -> Generator[TestClient, None, None]:
    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as session:
            yield session

    async def override_current_user() -> AuthUser:
        return AuthUser(
            username="admin",
            display_name="平台管理员",
            email="admin@example.test",
            roles=["admin"],
            permissions=["*"],
        )

    monkeypatch.setattr("app.api.v1.endpoints.test_runs.enqueue_test_run", lambda _: None)
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_current_user

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def create_project(client: TestClient, code: str = "worker-project") -> str:
    response = client.post("/api/v1/projects", json={"name": "Worker 项目", "code": code})
    assert response.status_code == 201
    return response.json()["data"]["id"]


def create_environment(client: TestClient, project_id: str) -> str:
    response = client.post(
        f"/api/v1/projects/{project_id}/environments",
        json={
            "name": "测试环境",
            "code": "test",
            "base_url": "https://test.example.test",
        },
    )
    assert response.status_code == 201
    return response.json()["data"]["id"]


def create_case(client: TestClient, project_id: str, name: str) -> str:
    response = client.post(
        f"/api/v1/projects/{project_id}/cases",
        json={
            "name": name,
            "case_type": "api",
            "priority": "P0",
            "status": "active",
            "tags": ["smoke"],
        },
    )
    assert response.status_code == 201
    case_id = response.json()["data"]["id"]
    step_response = client.post(
        f"/api/v1/projects/{project_id}/cases/{case_id}/steps",
        json={
            "step_order": 1,
            "step_type": "api",
            "name": f"执行{name}",
            "config": {
                "method": "POST",
                "url": "/api/check",
                "headers": {"X-Token": "{{TOKEN}}"},
                "body": {"case": name},
            },
            "assertion": {"status_code": 200, "jsonpath": {"$.code": 0}},
        },
    )
    assert step_response.status_code == 201
    return case_id


def create_suite_with_cases(client: TestClient, project_id: str) -> str:
    suite_response = client.post(
        f"/api/v1/projects/{project_id}/suites",
        json={"name": "冒烟测试", "suite_type": "smoke", "priority": "P0", "status": "active"},
    )
    assert suite_response.status_code == 201
    suite_id = suite_response.json()["data"]["id"]

    for index, name in enumerate(["登录接口成功", "订单创建流程"], start=1):
        case_id = create_case(client, project_id, name)
        bind_response = client.post(
            f"/api/v1/projects/{project_id}/suites/{suite_id}/cases",
            json={"case_id": case_id, "run_order": index, "enabled": True},
        )
        assert bind_response.status_code == 201

    return suite_id


def create_run(client: TestClient) -> str:
    project_id = create_project(client)
    environment_id = create_environment(client, project_id)
    suite_id = create_suite_with_cases(client, project_id)

    response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )
    assert response.status_code == 201
    return response.json()["data"]["id"]


def test_execute_test_run_marks_pending_run_passed(
    client: TestClient,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    run_id = create_run(client)

    transport = httpx.MockTransport(
        lambda request: httpx.Response(
            200,
            json={"code": 0, "path": str(request.url.path)},
            request=request,
        ),
    )

    async def execute_and_read() -> tuple[str, list[str], list[str]]:
        async with session_factory() as session, httpx.AsyncClient(transport=transport) as client:
            run = await execute_test_run(session, UUID(run_id), client=client)
            case_statuses = [item.status for item in run.cases]
            logs = [item.message for item in run.logs]
            return run.status, case_statuses, logs

    status, case_statuses, logs = anyio.run(execute_and_read)

    assert status == "passed"
    assert case_statuses == ["passed", "passed"]
    assert "test run started" in logs
    assert "test run finished" in logs


def test_execute_test_run_job_uses_worker_session_factory(
    client: TestClient,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    run_id = create_run(client)

    async def execute_job() -> str:
        return await execute_test_run_job(UUID(run_id), session_factory=session_factory)

    status = anyio.run(execute_job)

    assert status == "failed"


def test_mark_test_run_failed_writes_error_log(
    client: TestClient,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    run_id = create_run(client)

    async def fail_and_read() -> tuple[str, str, list[str]]:
        async with session_factory() as session:
            await mark_test_run_running(session, UUID(run_id))
            run = await mark_test_run_failed(
                session,
                UUID(run_id),
                error_message="worker crashed",
            )
            failed_case_status = next(item.status for item in run.cases if item.status == "failed")
            logs = [item.message for item in run.logs]
            return run.status, failed_case_status, logs

    status, failed_case_status, logs = anyio.run(fail_and_read)

    assert status == "failed"
    assert failed_case_status == "failed"
    assert "test run failed" in logs


def test_enqueue_test_run_returns_task_id_when_sender_succeeds(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FakeRedis:
        def set(self, *_: object, **__: object) -> bool:
            return True

    class FakeResult:
        id = "task-123"

    monkeypatch.setattr("app.workers.run_tasks.redis.Redis.from_url", lambda _: FakeRedis())

    task_id = enqueue_test_run(
        UUID("00000000-0000-0000-0000-000000000001"),
        task_sender=lambda _: FakeResult(),
    )

    assert task_id == "task-123"


def test_enqueue_test_run_skips_when_lock_exists(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeRedis:
        def set(self, *_: object, **__: object) -> bool:
            return False

    sent: list[str] = []
    monkeypatch.setattr("app.workers.run_tasks.redis.Redis.from_url", lambda _: FakeRedis())

    task_id = enqueue_test_run(
        UUID("00000000-0000-0000-0000-000000000001"),
        task_sender=lambda run_id: sent.append(run_id),  # type: ignore[arg-type]
    )

    assert task_id is None
    assert sent == []


def test_enqueue_test_run_returns_none_when_broker_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FakeRedis:
        def set(self, *_: object, **__: object) -> bool:
            return True

    def raise_connection_error(_: str) -> object:
        raise ConnectionError("redis unavailable")

    monkeypatch.setattr("app.workers.run_tasks.redis.Redis.from_url", lambda _: FakeRedis())

    task_id = enqueue_test_run(
        UUID("00000000-0000-0000-0000-000000000001"),
        task_sender=raise_connection_error,
    )

    assert task_id is None
