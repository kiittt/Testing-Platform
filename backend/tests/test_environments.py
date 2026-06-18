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


def create_project(client: TestClient, code: str = "environment-project") -> str:
    response = client.post(
        "/api/v1/projects",
        json={"name": "环境项目", "code": code},
    )
    assert response.status_code == 201
    return response.json()["data"]["id"]


def create_environment(client: TestClient, project_id: str, code: str = "dev") -> str:
    response = client.post(
        f"/api/v1/projects/{project_id}/environments",
        json={
            "name": "开发环境",
            "code": code,
            "base_url": "https://dev.example.test",
            "description": "日常开发联调环境",
        },
    )
    assert response.status_code == 201
    return response.json()["data"]["id"]


def test_environment_crud_flow(client: TestClient) -> None:
    project_id = create_project(client)

    create_response = client.post(
        f"/api/v1/projects/{project_id}/environments",
        json={
            "name": "开发环境",
            "code": "dev",
            "base_url": "https://dev.example.test",
            "description": "日常开发联调环境",
        },
    )
    assert create_response.status_code == 201
    created = create_response.json()["data"]
    assert created["name"] == "开发环境"
    assert created["code"] == "dev"
    assert created["base_url"] == "https://dev.example.test"
    assert created["status"] == "active"

    environment_id = created["id"]

    detail_response = client.get(f"/api/v1/projects/{project_id}/environments/{environment_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["data"]["id"] == environment_id

    list_response = client.get(f"/api/v1/projects/{project_id}/environments")
    assert list_response.status_code == 200
    assert len(list_response.json()["data"]) == 1

    update_response = client.put(
        f"/api/v1/projects/{project_id}/environments/{environment_id}",
        json={
            "name": "测试环境",
            "base_url": "https://test.example.test",
            "status": "readonly",
        },
    )
    assert update_response.status_code == 200
    updated = update_response.json()["data"]
    assert updated["name"] == "测试环境"
    assert updated["base_url"] == "https://test.example.test"
    assert updated["status"] == "readonly"

    status_response = client.patch(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/status",
        json={"status": "disabled"},
    )
    assert status_response.status_code == 200
    assert status_response.json()["data"]["status"] == "disabled"

    delete_response = client.delete(
        f"/api/v1/projects/{project_id}/environments/{environment_id}",
    )
    assert delete_response.status_code == 200
    assert delete_response.json() == {"code": 0, "message": "ok", "data": None}

    after_delete_response = client.get(f"/api/v1/projects/{project_id}/environments")
    assert after_delete_response.status_code == 200
    assert after_delete_response.json()["data"] == []


def test_environment_code_must_be_unique_in_active_project(client: TestClient) -> None:
    project_id = create_project(client)
    second_project_id = create_project(client, code="second-environment-project")
    environment_id = create_environment(client, project_id, code="dev")

    duplicate_response = client.post(
        f"/api/v1/projects/{project_id}/environments",
        json={
            "name": "重复环境",
            "code": "dev",
            "base_url": "https://duplicate.example.test",
        },
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "code": 40904,
        "message": "environment code already exists",
        "data": None,
    }

    same_code_other_project_response = client.post(
        f"/api/v1/projects/{second_project_id}/environments",
        json={
            "name": "另一个项目的开发环境",
            "code": "dev",
            "base_url": "https://other.example.test",
        },
    )
    assert same_code_other_project_response.status_code == 201

    delete_response = client.delete(
        f"/api/v1/projects/{project_id}/environments/{environment_id}",
    )
    assert delete_response.status_code == 200

    recreate_response = client.post(
        f"/api/v1/projects/{project_id}/environments",
        json={
            "name": "重新创建的开发环境",
            "code": "dev",
            "base_url": "https://recreated.example.test",
        },
    )
    assert recreate_response.status_code == 201


def test_environment_variable_crud_and_secret_masking(client: TestClient) -> None:
    project_id = create_project(client)
    environment_id = create_environment(client, project_id)

    public_response = client.post(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables",
        json={
            "key": "BASE_URL",
            "value": "https://api.dev.example.test",
            "description": "接口基础地址",
        },
    )
    assert public_response.status_code == 201
    public_variable = public_response.json()["data"]
    assert public_variable["value"] == "https://api.dev.example.test"
    assert public_variable["is_secret"] is False

    secret_response = client.post(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables",
        json={
            "key": "API_TOKEN",
            "value": "raw-secret-token",
            "is_secret": True,
            "description": "接口令牌",
        },
    )
    assert secret_response.status_code == 201
    secret_variable = secret_response.json()["data"]
    assert secret_variable["value"] == "******"
    assert secret_variable["is_secret"] is True

    variable_id = secret_variable["id"]

    list_response = client.get(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables",
    )
    assert list_response.status_code == 200
    variables = {item["key"]: item for item in list_response.json()["data"]}
    assert variables["BASE_URL"]["value"] == "https://api.dev.example.test"
    assert variables["API_TOKEN"]["value"] == "******"

    detail_response = client.get(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables/{variable_id}",
    )
    assert detail_response.status_code == 200
    assert detail_response.json()["data"]["value"] == "******"

    update_response = client.put(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables/{variable_id}",
        json={"key": "AUTH_TOKEN", "value": "changed-secret-token", "is_secret": True},
    )
    assert update_response.status_code == 200
    updated = update_response.json()["data"]
    assert updated["key"] == "AUTH_TOKEN"
    assert updated["value"] == "******"

    delete_response = client.delete(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables/{variable_id}",
    )
    assert delete_response.status_code == 200

    after_delete_response = client.get(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables",
    )
    assert after_delete_response.status_code == 200
    assert [item["key"] for item in after_delete_response.json()["data"]] == ["BASE_URL"]


def test_environment_variable_key_must_be_unique_in_active_environment(
    client: TestClient,
) -> None:
    project_id = create_project(client)
    environment_id = create_environment(client, project_id)

    first_response = client.post(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables",
        json={"key": "API_TOKEN", "value": "first-token", "is_secret": True},
    )
    assert first_response.status_code == 201
    variable_id = first_response.json()["data"]["id"]

    duplicate_response = client.post(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables",
        json={"key": "API_TOKEN", "value": "second-token", "is_secret": True},
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "code": 40905,
        "message": "environment variable key already exists",
        "data": None,
    }

    delete_response = client.delete(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables/{variable_id}",
    )
    assert delete_response.status_code == 200

    recreate_response = client.post(
        f"/api/v1/projects/{project_id}/environments/{environment_id}/variables",
        json={"key": "API_TOKEN", "value": "recreated-token", "is_secret": True},
    )
    assert recreate_response.status_code == 201


def test_environment_api_requires_auth() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/projects/00000000-0000-0000-0000-000000000000/environments")

    assert response.status_code == 401
    assert response.json() == {"code": 40100, "message": "not authenticated", "data": None}
