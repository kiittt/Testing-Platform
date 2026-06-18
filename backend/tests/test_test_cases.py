from collections.abc import AsyncGenerator, Generator
from typing import Optional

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


def create_project(client: TestClient, code: str = "case-project") -> str:
    response = client.post("/api/v1/projects", json={"name": "用例项目", "code": code})
    assert response.status_code == 201
    return response.json()["data"]["id"]


def create_module(client: TestClient, project_id: str, code: str = "auth") -> str:
    response = client.post(
        f"/api/v1/projects/{project_id}/modules",
        json={"name": "登录模块", "code": code, "sort_order": 1},
    )
    assert response.status_code == 201
    return response.json()["data"]["id"]


def create_case(client: TestClient, project_id: str, module_id: Optional[str] = None) -> str:
    payload = {
        "name": "登录接口成功",
        "case_type": "api",
        "priority": "P0",
        "status": "draft",
        "tags": ["auth", "smoke"],
        "description": "验证账号密码登录成功",
    }
    if module_id:
        payload["module_id"] = module_id

    response = client.post(f"/api/v1/projects/{project_id}/cases", json=payload)
    assert response.status_code == 201
    return response.json()["data"]["id"]


def test_api_test_case_crud_flow(client: TestClient) -> None:
    project_id = create_project(client)
    module_id = create_module(client, project_id)

    create_response = client.post(
        f"/api/v1/projects/{project_id}/cases",
        json={
            "name": "登录接口成功",
            "module_id": module_id,
            "case_type": "api",
            "priority": "P0",
            "status": "draft",
            "tags": ["auth", "smoke"],
            "description": "验证账号密码登录成功",
        },
    )
    assert create_response.status_code == 201
    created = create_response.json()["data"]
    assert created["name"] == "登录接口成功"
    assert created["module_id"] == module_id
    assert created["case_type"] == "api"
    assert created["priority"] == "P0"
    assert created["status"] == "draft"
    assert created["tags"] == ["auth", "smoke"]

    case_id = created["id"]

    detail_response = client.get(f"/api/v1/projects/{project_id}/cases/{case_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["data"]["id"] == case_id

    update_response = client.put(
        f"/api/v1/projects/{project_id}/cases/{case_id}",
        json={
            "name": "登录接口主流程",
            "priority": "P1",
            "status": "active",
            "tags": ["auth", "regression"],
        },
    )
    assert update_response.status_code == 200
    updated = update_response.json()["data"]
    assert updated["name"] == "登录接口主流程"
    assert updated["priority"] == "P1"
    assert updated["status"] == "active"
    assert updated["tags"] == ["auth", "regression"]

    status_response = client.patch(
        f"/api/v1/projects/{project_id}/cases/{case_id}/status",
        json={"status": "disabled"},
    )
    assert status_response.status_code == 200
    assert status_response.json()["data"]["status"] == "disabled"

    delete_response = client.delete(f"/api/v1/projects/{project_id}/cases/{case_id}")
    assert delete_response.status_code == 200
    assert delete_response.json() == {"code": 0, "message": "ok", "data": None}

    missing_response = client.get(f"/api/v1/projects/{project_id}/cases/{case_id}")
    assert missing_response.status_code == 404


def test_test_case_list_supports_filters(client: TestClient) -> None:
    project_id = create_project(client)
    module_id = create_module(client, project_id)
    second_module_id = create_module(client, project_id, code="order")

    cases = [
        {
            "name": "登录接口成功",
            "module_id": module_id,
            "case_type": "api",
            "priority": "P0",
            "status": "active",
            "description": "登录主流程",
        },
        {
            "name": "订单创建流程",
            "module_id": second_module_id,
            "case_type": "api",
            "priority": "P1",
            "status": "draft",
        },
        {
            "name": "登录页面按钮",
            "module_id": module_id,
            "case_type": "ui",
            "priority": "P2",
            "status": "active",
        },
    ]

    for payload in cases:
        response = client.post(f"/api/v1/projects/{project_id}/cases", json=payload)
        assert response.status_code == 201

    search_response = client.get(
        f"/api/v1/projects/{project_id}/cases",
        params={"keyword": "登录", "case_type": "api"},
    )
    assert search_response.status_code == 200
    search_data = search_response.json()["data"]
    assert search_data["total"] == 1
    assert search_data["items"][0]["name"] == "登录接口成功"

    module_response = client.get(
        f"/api/v1/projects/{project_id}/cases",
        params={"module_id": module_id, "status": "active", "page_size": 1},
    )
    assert module_response.status_code == 200
    module_data = module_response.json()["data"]
    assert module_data["total"] == 2
    assert module_data["page"] == 1
    assert module_data["page_size"] == 1
    assert len(module_data["items"]) == 1


def test_test_case_requires_module_in_same_project(client: TestClient) -> None:
    project_id = create_project(client)
    other_project_id = create_project(client, code="other-case-project")
    other_module_id = create_module(client, other_project_id)

    response = client.post(
        f"/api/v1/projects/{project_id}/cases",
        json={
            "name": "跨项目模块用例",
            "module_id": other_module_id,
            "case_type": "api",
        },
    )

    assert response.status_code == 404
    assert response.json()["message"] == "project module not found"


def test_test_case_steps_support_multiple_api_steps(client: TestClient) -> None:
    project_id = create_project(client)
    case_id = create_case(client, project_id)

    first_response = client.post(
        f"/api/v1/projects/{project_id}/cases/{case_id}/steps",
        json={
            "step_order": 1,
            "step_type": "api",
            "name": "请求登录接口",
            "config": {
                "method": "POST",
                "url": "/api/auth/login",
                "headers": {"Content-Type": "application/json"},
                "body": {"username": "{{username}}", "password": "{{password}}"},
            },
            "assertion": {"status_code": 200, "jsonpath": {"$.code": 0}},
        },
    )
    assert first_response.status_code == 201
    first_step = first_response.json()["data"]
    assert first_step["step_type"] == "api"
    assert first_step["config"]["method"] == "POST"
    assert first_step["assertion"]["status_code"] == 200

    second_response = client.post(
        f"/api/v1/projects/{project_id}/cases/{case_id}/steps",
        json={
            "step_order": 2,
            "step_type": "api",
            "name": "查询当前用户",
            "config": {"method": "GET", "url": "/api/auth/me"},
            "assertion": {"status_code": 200},
        },
    )
    assert second_response.status_code == 201

    list_response = client.get(f"/api/v1/projects/{project_id}/cases/{case_id}/steps")
    assert list_response.status_code == 200
    steps = list_response.json()["data"]
    assert [step["name"] for step in steps] == ["请求登录接口", "查询当前用户"]

    step_id = first_step["id"]
    update_response = client.put(
        f"/api/v1/projects/{project_id}/cases/{case_id}/steps/{step_id}",
        json={
            "name": "请求登录接口并提取 Token",
            "assertion": {"status_code": 200, "extract": {"token": "$.data.access_token"}},
        },
    )
    assert update_response.status_code == 200
    assert update_response.json()["data"]["name"] == "请求登录接口并提取 Token"
    assert update_response.json()["data"]["assertion"]["extract"]["token"] == "$.data.access_token"

    delete_response = client.delete(
        f"/api/v1/projects/{project_id}/cases/{case_id}/steps/{step_id}",
    )
    assert delete_response.status_code == 200

    after_delete_response = client.get(f"/api/v1/projects/{project_id}/cases/{case_id}/steps")
    assert after_delete_response.status_code == 200
    assert [step["name"] for step in after_delete_response.json()["data"]] == ["查询当前用户"]


def test_test_case_variable_crud_and_unique_key(client: TestClient) -> None:
    project_id = create_project(client)
    case_id = create_case(client, project_id)

    create_response = client.post(
        f"/api/v1/projects/{project_id}/cases/{case_id}/variables",
        json={"key": "username", "value": "admin", "source": "static"},
    )
    assert create_response.status_code == 201
    variable = create_response.json()["data"]
    assert variable["key"] == "username"
    assert variable["value"] == "admin"
    assert variable["source"] == "static"

    duplicate_response = client.post(
        f"/api/v1/projects/{project_id}/cases/{case_id}/variables",
        json={"key": "username", "value": "tester", "source": "static"},
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "code": 40906,
        "message": "test case variable key already exists",
        "data": None,
    }

    variable_id = variable["id"]
    update_response = client.put(
        f"/api/v1/projects/{project_id}/cases/{case_id}/variables/{variable_id}",
        json={"key": "account", "source": "env", "value": "ADMIN_USER"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["data"]["key"] == "account"
    assert update_response.json()["data"]["source"] == "env"

    list_response = client.get(f"/api/v1/projects/{project_id}/cases/{case_id}/variables")
    assert list_response.status_code == 200
    assert [item["key"] for item in list_response.json()["data"]] == ["account"]

    delete_response = client.delete(
        f"/api/v1/projects/{project_id}/cases/{case_id}/variables/{variable_id}",
    )
    assert delete_response.status_code == 200

    recreate_response = client.post(
        f"/api/v1/projects/{project_id}/cases/{case_id}/variables",
        json={"key": "account", "value": "admin", "source": "static"},
    )
    assert recreate_response.status_code == 201


def test_test_case_api_requires_auth() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/projects/00000000-0000-0000-0000-000000000000/cases")

    assert response.status_code == 401
    assert response.json() == {"code": 40100, "message": "not authenticated", "data": None}
