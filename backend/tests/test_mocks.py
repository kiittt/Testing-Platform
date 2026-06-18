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
def client() -> Generator[TestClient, None, None]:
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
    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = override_current_user

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    anyio.run(drop_tables)


def create_project(client: TestClient, code: str = "mock-project") -> str:
    response = client.post("/api/v1/projects", json={"name": "Mock 项目", "code": code})
    assert response.status_code == 201
    return response.json()["data"]["id"]


def create_environment(client: TestClient, project_id: str, code: str = "test") -> str:
    response = client.post(
        f"/api/v1/projects/{project_id}/environments",
        json={
            "name": "测试环境",
            "code": code,
            "base_url": "https://test.example.test",
        },
    )
    assert response.status_code == 201
    return response.json()["data"]["id"]


def create_endpoint(client: TestClient, project_id: str, environment_id: str) -> str:
    response = client.post(
        f"/api/v1/projects/{project_id}/mocks",
        json={
            "environment_id": environment_id,
            "name": "登录 Mock",
            "method": "POST",
            "path": "/api/auth/login",
            "status": "active",
        },
    )
    assert response.status_code == 201
    return response.json()["data"]["id"]


def test_mock_endpoint_crud_and_filters(client: TestClient) -> None:
    project_id = create_project(client)
    environment_id = create_environment(client, project_id)

    create_response = client.post(
        f"/api/v1/projects/{project_id}/mocks",
        json={
            "environment_id": environment_id,
            "name": "登录 Mock",
            "method": "POST",
            "path": "/api/auth/login",
            "status": "active",
        },
    )
    assert create_response.status_code == 201
    created = create_response.json()["data"]
    assert created["name"] == "登录 Mock"
    assert created["method"] == "POST"
    assert created["path"] == "/api/auth/login"
    assert created["status"] == "active"

    endpoint_id = created["id"]

    detail_response = client.get(f"/api/v1/projects/{project_id}/mocks/{endpoint_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["data"]["id"] == endpoint_id

    list_response = client.get(
        f"/api/v1/projects/{project_id}/mocks",
        params={"keyword": "登录", "method": "POST", "status": "active"},
    )
    assert list_response.status_code == 200
    list_data = list_response.json()["data"]
    assert list_data["total"] == 1
    assert list_data["items"][0]["path"] == "/api/auth/login"

    update_response = client.put(
        f"/api/v1/projects/{project_id}/mocks/{endpoint_id}",
        json={
            "name": "登录成功 Mock",
            "path": "/api/v1/auth/login",
            "status": "disabled",
        },
    )
    assert update_response.status_code == 200
    updated = update_response.json()["data"]
    assert updated["name"] == "登录成功 Mock"
    assert updated["path"] == "/api/v1/auth/login"
    assert updated["status"] == "disabled"

    status_response = client.patch(
        f"/api/v1/projects/{project_id}/mocks/{endpoint_id}/status",
        json={"status": "active"},
    )
    assert status_response.status_code == 200
    assert status_response.json()["data"]["status"] == "active"

    delete_response = client.delete(f"/api/v1/projects/{project_id}/mocks/{endpoint_id}")
    assert delete_response.status_code == 200
    assert delete_response.json() == {"code": 0, "message": "ok", "data": None}

    missing_response = client.get(f"/api/v1/projects/{project_id}/mocks/{endpoint_id}")
    assert missing_response.status_code == 404


def test_mock_endpoint_path_unique_and_reusable_after_delete(client: TestClient) -> None:
    project_id = create_project(client)
    environment_id = create_environment(client, project_id)
    second_environment_id = create_environment(client, project_id, code="dev")
    endpoint_id = create_endpoint(client, project_id, environment_id)

    duplicate_response = client.post(
        f"/api/v1/projects/{project_id}/mocks",
        json={
            "environment_id": environment_id,
            "name": "重复登录 Mock",
            "method": "POST",
            "path": "/api/auth/login",
        },
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "code": 40908,
        "message": "mock endpoint path already exists",
        "data": None,
    }

    other_environment_response = client.post(
        f"/api/v1/projects/{project_id}/mocks",
        json={
            "environment_id": second_environment_id,
            "name": "其他环境登录 Mock",
            "method": "POST",
            "path": "/api/auth/login",
        },
    )
    assert other_environment_response.status_code == 201

    delete_response = client.delete(f"/api/v1/projects/{project_id}/mocks/{endpoint_id}")
    assert delete_response.status_code == 200

    recreate_response = client.post(
        f"/api/v1/projects/{project_id}/mocks",
        json={
            "environment_id": environment_id,
            "name": "重新创建登录 Mock",
            "method": "POST",
            "path": "/api/auth/login",
        },
    )
    assert recreate_response.status_code == 201


def test_mock_endpoint_requires_environment_in_same_project(client: TestClient) -> None:
    project_id = create_project(client)
    other_project_id = create_project(client, code="other-mock-project")
    other_environment_id = create_environment(client, other_project_id)

    response = client.post(
        f"/api/v1/projects/{project_id}/mocks",
        json={
            "environment_id": other_environment_id,
            "name": "跨项目环境 Mock",
            "method": "GET",
            "path": "/api/users",
        },
    )

    assert response.status_code == 404
    assert response.json()["message"] == "environment not found"


def test_mock_rule_crud_json_fields_and_unique_name(client: TestClient) -> None:
    project_id = create_project(client)
    environment_id = create_environment(client, project_id)
    endpoint_id = create_endpoint(client, project_id, environment_id)

    create_response = client.post(
        f"/api/v1/projects/{project_id}/mocks/{endpoint_id}/rules",
        json={
            "name": "登录成功",
            "priority": 1,
            "match_type": "json_path",
            "match_config": {"body": {"$.username": "admin"}},
            "response_status": 200,
            "response_headers": {"Content-Type": "application/json"},
            "response_body": {"code": 0, "data": {"token": "mock-token"}},
            "delay_ms": 120,
            "enabled": True,
        },
    )
    assert create_response.status_code == 201
    created = create_response.json()["data"]
    assert created["match_config"]["body"]["$.username"] == "admin"
    assert created["response_headers"]["Content-Type"] == "application/json"
    assert created["response_body"]["data"]["token"] == "mock-token"
    assert created["delay_ms"] == 120

    duplicate_response = client.post(
        f"/api/v1/projects/{project_id}/mocks/{endpoint_id}/rules",
        json={
            "name": "登录成功",
            "priority": 2,
            "match_type": "exact",
            "response_status": 200,
        },
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "code": 40909,
        "message": "mock rule name already exists",
        "data": None,
    }

    rule_id = created["id"]
    update_response = client.put(
        f"/api/v1/projects/{project_id}/mocks/{endpoint_id}/rules/{rule_id}",
        json={
            "name": "登录失败",
            "priority": 2,
            "match_type": "contains",
            "match_config": {"body": {"username": "locked"}},
            "response_status": 401,
            "response_headers": {"X-Mock": "locked"},
            "response_body": {"code": 40101, "message": "locked"},
            "delay_ms": 300,
            "enabled": False,
        },
    )
    assert update_response.status_code == 200
    updated = update_response.json()["data"]
    assert updated["name"] == "登录失败"
    assert updated["response_status"] == 401
    assert updated["enabled"] is False

    list_response = client.get(f"/api/v1/projects/{project_id}/mocks/{endpoint_id}/rules")
    assert list_response.status_code == 200
    assert [item["name"] for item in list_response.json()["data"]] == ["登录失败"]

    delete_response = client.delete(
        f"/api/v1/projects/{project_id}/mocks/{endpoint_id}/rules/{rule_id}",
    )
    assert delete_response.status_code == 200

    recreate_response = client.post(
        f"/api/v1/projects/{project_id}/mocks/{endpoint_id}/rules",
        json={"name": "登录失败", "priority": 1, "response_status": 200},
    )
    assert recreate_response.status_code == 201


def test_mock_api_requires_auth() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/projects/00000000-0000-0000-0000-000000000000/mocks")

    assert response.status_code == 401
    assert response.json() == {"code": 40100, "message": "not authenticated", "data": None}
