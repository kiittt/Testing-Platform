from collections.abc import AsyncGenerator, Generator
from uuid import UUID

import anyio
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.services.test_run import execute_test_run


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

    monkeypatch.setattr("app.api.v1.endpoints.test_runs.enqueue_test_run", lambda _: None)
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def assert_success(response: httpx.Response, status_code: int = 200) -> dict:
    assert response.status_code == status_code
    payload = response.json()
    assert payload["code"] == 0
    assert payload["message"] == "ok"
    return payload["data"]


def auth_headers(client: TestClient) -> dict[str, str]:
    data = assert_success(
        client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "admin123"},
        ),
    )
    return {"Authorization": f"Bearer {data['access_token']}"}


def test_mvp_project_case_suite_execution_report_flow(
    client: TestClient,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    headers = auth_headers(client)

    project = assert_success(
        client.post(
            "/api/v1/projects",
            headers=headers,
            json={"name": "Day 27 联调项目", "code": "DAY27"},
        ),
        status_code=201,
    )
    project_id = project["id"]

    module = assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/modules",
            headers=headers,
            json={"name": "登录模块", "code": "auth", "sort_order": 1},
        ),
        status_code=201,
    )

    environment = assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/environments",
            headers=headers,
            json={
                "name": "联调环境",
                "code": "test",
                "base_url": "https://api.day27.test",
                "status": "active",
            },
        ),
        status_code=201,
    )
    environment_id = environment["id"]

    assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/environments/{environment_id}/variables",
            headers=headers,
            json={"key": "TOKEN", "value": "env-token", "is_secret": True},
        ),
        status_code=201,
    )

    case = assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/cases",
            headers=headers,
            json={
                "name": "登录并查询用户",
                "module_id": module["id"],
                "case_type": "api",
                "priority": "P0",
                "status": "active",
                "tags": ["smoke", "mvp"],
            },
        ),
        status_code=201,
    )
    case_id = case["id"]

    assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/cases/{case_id}/variables",
            headers=headers,
            json={"key": "username", "value": "admin", "source": "static"},
        ),
        status_code=201,
    )

    assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/cases/{case_id}/steps",
            headers=headers,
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
        ),
        status_code=201,
    )

    assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/cases/{case_id}/steps",
            headers=headers,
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
        ),
        status_code=201,
    )

    suite = assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/suites",
            headers=headers,
            json={
                "name": "Day 27 冒烟套件",
                "suite_type": "smoke",
                "priority": "P0",
                "status": "active",
            },
        ),
        status_code=201,
    )
    suite_id = suite["id"]

    assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/suites/{suite_id}/cases",
            headers=headers,
            json={"case_id": case_id, "run_order": 1, "enabled": True},
        ),
        status_code=201,
    )

    created_run = assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/runs",
            headers=headers,
            json={"suite_id": suite_id, "environment_id": environment_id},
        ),
        status_code=201,
    )
    run_id = created_run["id"]
    run_case_id = created_run["cases"][0]["id"]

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

    async def execute_created_run() -> str:
        async with session_factory() as session:
            async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http_client:
                run = await execute_test_run(session, UUID(run_id), client=http_client)
                return run.status

    assert anyio.run(execute_created_run) == "passed"

    list_data = assert_success(
        client.get(
            f"/api/v1/projects/{project_id}/runs",
            headers=headers,
            params={"keyword": "Day 27", "status": "passed", "page": 1, "page_size": 20},
        ),
    )
    assert list_data["total"] == 1
    assert list_data["items"][0]["id"] == run_id
    assert list_data["items"][0]["passed_count"] == 1

    detail = assert_success(
        client.get(f"/api/v1/projects/{project_id}/runs/{run_id}", headers=headers),
    )
    assert detail["run_no"].startswith("RUN-")
    assert detail["status"] == "passed"
    assert detail["total_count"] == 1
    assert detail["cases"][0]["status"] == "passed"

    cases = assert_success(
        client.get(f"/api/v1/projects/{project_id}/runs/{run_id}/cases", headers=headers),
    )
    assert cases == detail["cases"]

    logs = assert_success(
        client.get(f"/api/v1/projects/{project_id}/runs/{run_id}/logs", headers=headers),
    )
    assert [log["message"] for log in logs] == [
        "test run created",
        "test run started",
        "test case started",
        "test case passed",
        "test run finished",
    ]

    steps = assert_success(
        client.get(
            f"/api/v1/projects/{project_id}/runs/{run_id}/cases/{run_case_id}/steps",
            headers=headers,
        ),
    )
    assert [step["status"] for step in steps] == ["passed", "passed"]
    assert steps[0]["request_snapshot"]["url"] == "https://api.day27.test/login"
    assert steps[1]["request_snapshot"]["headers"]["Authorization"] == "Bearer step-token"
    assert steps[1]["response_snapshot"]["body"]["data"]["username"] == "admin"
