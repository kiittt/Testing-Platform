from collections.abc import AsyncGenerator, Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.api.deps import get_current_user
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.schemas.auth import AuthUser


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch) -> Generator[TestClient, None, None]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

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

    async def create_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    async def drop_tables() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()

    import anyio

    anyio.run(create_tables)
    monkeypatch.setattr("app.api.v1.endpoints.test_runs.enqueue_test_run", lambda _: None)
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_current_user

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    anyio.run(drop_tables)


def create_project(client: TestClient, code: str = "run-project") -> str:
    response = client.post("/api/v1/projects", json={"name": "执行项目", "code": code})
    assert response.status_code == 201
    return response.json()["data"]["id"]


def create_environment(client: TestClient, project_id: str, code: str = "test") -> str:
    response = client.post(
        f"/api/v1/projects/{project_id}/environments",
        json={
            "name": "测试环境",
            "code": code,
            "base_url": "https://test.example.test",
            "status": "active",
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
    return response.json()["data"]["id"]


def create_suite(client: TestClient, project_id: str, name: str = "冒烟测试") -> str:
    response = client.post(
        f"/api/v1/projects/{project_id}/suites",
        json={
            "name": name,
            "suite_type": "smoke",
            "priority": "P0",
            "status": "active",
        },
    )
    assert response.status_code == 201
    return response.json()["data"]["id"]


def bind_suite_case(
    client: TestClient,
    project_id: str,
    suite_id: str,
    case_id: str,
    *,
    run_order: int,
    enabled: bool = True,
) -> str:
    response = client.post(
        f"/api/v1/projects/{project_id}/suites/{suite_id}/cases",
        json={"case_id": case_id, "run_order": run_order, "enabled": enabled},
    )
    assert response.status_code == 201
    return response.json()["data"]["id"]


def create_run_fixture(client: TestClient) -> tuple[str, str, str, str]:
    project_id = create_project(client)
    environment_id = create_environment(client, project_id)
    suite_id = create_suite(client, project_id)
    first_case_id = create_case(client, project_id, "登录接口成功")
    second_case_id = create_case(client, project_id, "订单创建流程")
    disabled_case_id = create_case(client, project_id, "禁用用例")

    bind_suite_case(client, project_id, suite_id, second_case_id, run_order=2)
    bind_suite_case(client, project_id, suite_id, first_case_id, run_order=1)
    bind_suite_case(client, project_id, suite_id, disabled_case_id, run_order=3, enabled=False)

    return project_id, suite_id, environment_id, first_case_id


def test_create_test_run_creates_pending_cases_and_initial_log(client: TestClient) -> None:
    project_id, suite_id, environment_id, _ = create_run_fixture(client)

    response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={
            "suite_id": suite_id,
            "environment_id": environment_id,
            "trigger_type": "manual",
        },
    )

    assert response.status_code == 201
    created = response.json()["data"]
    assert created["run_no"].startswith("RUN-")
    assert created["project_id"] == project_id
    assert created["suite_id"] == suite_id
    assert created["environment_id"] == environment_id
    assert created["trigger_type"] == "manual"
    assert created["status"] == "pending"
    assert created["total_count"] == 2
    assert created["passed_count"] == 0
    assert created["failed_count"] == 0
    assert created["skipped_count"] == 0
    assert created["created_by"] is not None
    assert len(created["cases"]) == 2
    assert {item["case_name"] for item in created["cases"]} == {"登录接口成功", "订单创建流程"}
    assert {item["status"] for item in created["cases"]} == {"pending"}

    run_id = created["id"]
    detail_response = client.get(f"/api/v1/projects/{project_id}/runs/{run_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["data"]["id"] == run_id

    cases_response = client.get(f"/api/v1/projects/{project_id}/runs/{run_id}/cases")
    assert cases_response.status_code == 200
    assert len(cases_response.json()["data"]) == 2

    logs_response = client.get(f"/api/v1/projects/{project_id}/runs/{run_id}/logs")
    assert logs_response.status_code == 200
    logs = logs_response.json()["data"]
    assert len(logs) == 1
    assert logs[0]["level"] == "info"
    assert logs[0]["message"] == "test run created"
    assert logs[0]["context"]["suite_id"] == suite_id


def test_test_run_list_supports_filters_and_keyword(client: TestClient) -> None:
    project_id, suite_id, environment_id, _ = create_run_fixture(client)
    second_environment_id = create_environment(client, project_id, code="staging")

    first_response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id, "trigger_type": "manual"},
    )
    assert first_response.status_code == 201

    second_response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={
            "suite_id": suite_id,
            "environment_id": second_environment_id,
            "trigger_type": "ci",
        },
    )
    assert second_response.status_code == 201

    list_response = client.get(
        f"/api/v1/projects/{project_id}/runs",
        params={"status": "pending", "trigger_type": "ci", "page_size": 1},
    )
    assert list_response.status_code == 200
    list_data = list_response.json()["data"]
    assert list_data["total"] == 1
    assert list_data["page_size"] == 1
    assert list_data["items"][0]["trigger_type"] == "ci"

    keyword_response = client.get(
        f"/api/v1/projects/{project_id}/runs",
        params={"keyword": "冒烟"},
    )
    assert keyword_response.status_code == 200
    assert keyword_response.json()["data"]["total"] == 2


def test_create_test_run_rejects_duplicate_active_suite_run(client: TestClient) -> None:
    project_id, suite_id, environment_id, _ = create_run_fixture(client)

    first_response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )
    assert first_response.status_code == 201

    duplicate_response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )

    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "code": 40011,
        "message": "test suite is already running",
        "data": None,
    }


def test_cancel_pending_test_run_marks_cases_skipped(client: TestClient) -> None:
    project_id, suite_id, environment_id, _ = create_run_fixture(client)
    run_response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )
    assert run_response.status_code == 201
    run_id = run_response.json()["data"]["id"]

    cancel_response = client.patch(f"/api/v1/projects/{project_id}/runs/{run_id}/cancel")

    assert cancel_response.status_code == 200
    canceled = cancel_response.json()["data"]
    assert canceled["status"] == "canceled"
    assert {item["status"] for item in canceled["cases"]} == {"skipped"}

    logs_response = client.get(f"/api/v1/projects/{project_id}/runs/{run_id}/logs")
    assert logs_response.status_code == 200
    assert "test run canceled" in [item["message"] for item in logs_response.json()["data"]]

    new_run_response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )
    assert new_run_response.status_code == 201


def test_retry_finished_test_run_creates_new_pending_run(client: TestClient) -> None:
    project_id, suite_id, environment_id, _ = create_run_fixture(client)
    run_response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )
    assert run_response.status_code == 201
    source_run = run_response.json()["data"]

    cancel_response = client.patch(f"/api/v1/projects/{project_id}/runs/{source_run['id']}/cancel")
    assert cancel_response.status_code == 200

    retry_response = client.post(f"/api/v1/projects/{project_id}/runs/{source_run['id']}/retry")

    assert retry_response.status_code == 201
    retry_run = retry_response.json()["data"]
    assert retry_run["id"] != source_run["id"]
    assert retry_run["run_no"] != source_run["run_no"]
    assert retry_run["suite_id"] == suite_id
    assert retry_run["environment_id"] == environment_id
    assert retry_run["status"] == "pending"
    assert {item["status"] for item in retry_run["cases"]} == {"pending"}

    logs_response = client.get(f"/api/v1/projects/{project_id}/runs/{retry_run['id']}/logs")
    assert logs_response.status_code == 200
    logs = logs_response.json()["data"]
    assert "test run retried" in [item["message"] for item in logs]
    retry_log = next(item for item in logs if item["message"] == "test run retried")
    assert retry_log["context"]["source_run_id"] == source_run["id"]
    assert retry_log["context"]["source_run_no"] == source_run["run_no"]


def test_retry_active_test_run_is_rejected(client: TestClient) -> None:
    project_id, suite_id, environment_id, _ = create_run_fixture(client)
    run_response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )
    assert run_response.status_code == 201
    run_id = run_response.json()["data"]["id"]

    retry_response = client.post(f"/api/v1/projects/{project_id}/runs/{run_id}/retry")

    assert retry_response.status_code == 400
    assert retry_response.json() == {
        "code": 40013,
        "message": "test run is still active",
        "data": None,
    }


def test_test_run_log_creation_and_incremental_query(client: TestClient) -> None:
    project_id, suite_id, environment_id, _ = create_run_fixture(client)
    run_response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )
    assert run_response.status_code == 201
    run_id = run_response.json()["data"]["id"]

    warning_response = client.post(
        f"/api/v1/projects/{project_id}/runs/{run_id}/logs",
        json={
            "level": "warning",
            "message": "environment variable is missing",
            "context": {"key": "TOKEN"},
        },
    )
    assert warning_response.status_code == 201
    warning_log = warning_response.json()["data"]
    assert warning_log["level"] == "warning"
    assert warning_log["context"]["key"] == "TOKEN"

    error_response = client.post(
        f"/api/v1/projects/{project_id}/runs/{run_id}/logs",
        json={"level": "error", "message": "assertion failed"},
    )
    assert error_response.status_code == 201

    warning_list_response = client.get(
        f"/api/v1/projects/{project_id}/runs/{run_id}/logs",
        params={"level": "warning"},
    )
    assert warning_list_response.status_code == 200
    warning_logs = warning_list_response.json()["data"]
    assert len(warning_logs) == 1
    assert warning_logs[0]["id"] == warning_log["id"]

    incremental_response = client.get(
        f"/api/v1/projects/{project_id}/runs/{run_id}/logs",
        params={"after_id": warning_log["id"]},
    )
    assert incremental_response.status_code == 200
    incremental_logs = incremental_response.json()["data"]
    assert [item["message"] for item in incremental_logs] == ["assertion failed"]


def test_test_run_log_incremental_query_keeps_same_timestamp_logs(client: TestClient) -> None:
    project_id, suite_id, environment_id, _ = create_run_fixture(client)
    run_response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )
    assert run_response.status_code == 201
    run_id = run_response.json()["data"]["id"]

    first_response = client.post(
        f"/api/v1/projects/{project_id}/runs/{run_id}/logs",
        json={"level": "info", "message": "worker accepted"},
    )
    assert first_response.status_code == 201

    second_response = client.post(
        f"/api/v1/projects/{project_id}/runs/{run_id}/logs",
        json={"level": "info", "message": "worker started"},
    )
    assert second_response.status_code == 201

    first_log = first_response.json()["data"]
    incremental_response = client.get(
        f"/api/v1/projects/{project_id}/runs/{run_id}/logs",
        params={"after_created_at": first_log["created_at"]},
    )

    assert incremental_response.status_code == 200
    incremental_logs = incremental_response.json()["data"]
    assert "worker started" in [item["message"] for item in incremental_logs]


def test_create_test_run_rejects_empty_suite(client: TestClient) -> None:
    project_id = create_project(client)
    environment_id = create_environment(client, project_id)
    suite_id = create_suite(client, project_id)

    response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )

    assert response.status_code == 400
    assert response.json() == {
        "code": 40010,
        "message": "test suite has no enabled cases",
        "data": None,
    }


def test_create_test_run_requires_relations_in_same_project(client: TestClient) -> None:
    project_id, suite_id, _, _ = create_run_fixture(client)
    other_project_id = create_project(client, code="other-run-project")
    other_environment_id = create_environment(client, other_project_id)

    response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": other_environment_id},
    )

    assert response.status_code == 404
    assert response.json()["message"] == "environment not found"


def test_create_test_run_rejects_disabled_environment(client: TestClient) -> None:
    project_id, suite_id, environment_id, _ = create_run_fixture(client)

    status_response = client.patch(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/status",
        json={"status": "disabled"},
    )
    assert status_response.status_code == 200

    response = client.post(
        f"/api/v1/projects/{project_id}/runs",
        json={"suite_id": suite_id, "environment_id": environment_id},
    )

    assert response.status_code == 400
    assert response.json() == {
        "code": 40009,
        "message": "environment is disabled",
        "data": None,
    }


def test_test_run_api_requires_auth() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/projects/00000000-0000-0000-0000-000000000000/runs")

    assert response.status_code == 401
    assert response.json() == {"code": 40100, "message": "not authenticated", "data": None}
