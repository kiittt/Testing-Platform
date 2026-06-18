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
from app.services.test_run import execute_test_run, list_test_run_steps
from app.test_engine.api_runner import resolve_json_path, substitute_variables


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


def create_project(client: TestClient) -> str:
    response = client.post("/api/v1/projects", json={"name": "执行引擎项目", "code": "engine"})
    assert response.status_code == 201
    return response.json()["data"]["id"]


def create_environment(client: TestClient, project_id: str) -> str:
    response = client.post(
        f"/api/v1/projects/{project_id}/environments",
        json={
            "name": "测试环境",
            "code": "test",
            "base_url": "https://api.example.test",
            "status": "active",
        },
    )
    assert response.status_code == 201
    environment_id = response.json()["data"]["id"]
    variable_response = client.post(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables",
        json={"key": "TOKEN", "value": "env-token", "is_secret": True},
    )
    assert variable_response.status_code == 201
    return environment_id


def create_case_with_steps(client: TestClient, project_id: str) -> str:
    case_response = client.post(
        f"/api/v1/projects/{project_id}/cases",
        json={
            "name": "登录并查询用户",
            "case_type": "api",
            "priority": "P0",
            "status": "active",
            "tags": ["smoke"],
        },
    )
    assert case_response.status_code == 201
    case_id = case_response.json()["data"]["id"]

    variable_response = client.post(
        f"/api/v1/projects/{project_id}/cases/{case_id}/variables",
        json={"key": "username", "value": "admin", "source": "static"},
    )
    assert variable_response.status_code == 201

    login_step_response = client.post(
        f"/api/v1/projects/{project_id}/cases/{case_id}/steps",
        json={
            "step_order": 1,
            "step_type": "api",
            "name": "登录",
            "config": {
                "method": "POST",
                "url": "/login",
                "headers": {"Authorization": "Bearer {{TOKEN}}"},
                "body": {"username": "{{username}}"},
            },
            "assertion": {
                "status_code": 200,
                "jsonpath": {"$.code": 0},
                "extract": {"access_token": "$.data.access_token"},
            },
        },
    )
    assert login_step_response.status_code == 201

    profile_step_response = client.post(
        f"/api/v1/projects/{project_id}/cases/{case_id}/steps",
        json={
            "step_order": 2,
            "step_type": "api",
            "name": "查询用户",
            "config": {
                "method": "GET",
                "url": "/profile",
                "headers": {"Authorization": "Bearer {{access_token}}"},
            },
            "assertion": {"status_code": 200, "jsonpath": {"$.data.username": "admin"}},
        },
    )
    assert profile_step_response.status_code == 201
    return case_id


def create_suite_and_run(client: TestClient) -> tuple[str, str, str]:
    project_id = create_project(client)
    environment_id = create_environment(client, project_id)
    case_id = create_case_with_steps(client, project_id)
    suite_response = client.post(
        f"/api/v1/projects/{project_id}/suites",
        json={"name": "冒烟套件", "suite_type": "smoke", "priority": "P0", "status": "active"},
    )
    assert suite_response.status_code == 201
    suite_id = suite_response.json()["data"]["id"]
    bind_response = client.post(
        f"/api/v1/projects/{project_id}/suites/{suite_id}/cases",
        json={"case_id": case_id, "run_order": 1, "enabled": True},
    )
    assert bind_response.status_code == 201
    run_response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )
    assert run_response.status_code == 201
    run_data = run_response.json()["data"]
    return project_id, run_data["id"], run_data["cases"][0]["id"]


def test_substitute_variables_recurses_nested_values() -> None:
    rendered = substitute_variables(
        {"headers": {"Authorization": "Bearer {{token}}"}, "tags": ["{{env}}"]},
        {"token": "abc", "env": "test"},
    )

    assert rendered == {"headers": {"Authorization": "Bearer abc"}, "tags": ["test"]}


def test_resolve_json_path_supports_nested_keys_and_indexes() -> None:
    payload = {"data": {"items": [{"name": "first"}, {"name": "second"}]}}

    assert resolve_json_path(payload, "$.data.items[1].name") == "second"


def test_execute_api_test_run_writes_step_snapshots(
    client: TestClient,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    project_id, run_id, run_case_id = create_suite_and_run(client)

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/login":
            assert request.headers["authorization"] == "Bearer env-token"
            return httpx.Response(
                200,
                json={"code": 0, "data": {"access_token": "step-token"}},
                request=request,
            )
        if request.url.path == "/profile":
            assert request.headers["authorization"] == "Bearer step-token"
            return httpx.Response(
                200,
                json={"data": {"username": "admin"}},
                request=request,
            )
        return httpx.Response(404, json={"message": "not found"}, request=request)

    transport = httpx.MockTransport(handler)

    async def execute_and_read() -> tuple[str, list[str], list[str]]:
        async with session_factory() as session, httpx.AsyncClient(transport=transport) as client:
            run = await execute_test_run(session, UUID(run_id), client=client)
            run_steps = await list_test_run_steps(
                session,
                UUID(project_id),
                UUID(run_id),
                UUID(run_case_id),
            )
            return (
                run.status,
                [step.status for step in run_steps],
                [step.request_snapshot["url"] for step in run_steps],
            )

    run_status, step_statuses, request_urls = anyio.run(execute_and_read)

    assert run_status == "passed"
    assert step_statuses == ["passed", "passed"]
    assert request_urls == ["https://api.example.test/login", "https://api.example.test/profile"]


def test_execute_api_test_run_records_assertion_failure(
    client: TestClient,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    project_id, run_id, run_case_id = create_suite_and_run(client)
    transport = httpx.MockTransport(
        lambda request: httpx.Response(
            200,
            json={"code": 1, "data": {"access_token": "bad-token"}},
            request=request,
        ),
    )

    async def execute_and_read() -> tuple[str, str, str]:
        async with session_factory() as session, httpx.AsyncClient(transport=transport) as client:
            run = await execute_test_run(session, UUID(run_id), client=client)
            run_steps = await list_test_run_steps(
                session,
                UUID(project_id),
                UUID(run_id),
                UUID(run_case_id),
            )
            return run.status, run.cases[0].status, run_steps[0].error_message or ""

    run_status, case_status, error_message = anyio.run(execute_and_read)

    assert run_status == "failed"
    assert case_status == "failed"
    assert "jsonpath $.code expected 0" in error_message
