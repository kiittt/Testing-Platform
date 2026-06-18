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


def test_project_crud_flow(client: TestClient) -> None:
    create_response = client.post(
        "/api/v1/projects",
        json={
            "name": "Web 应用回归",
            "code": "web-regression",
            "description": "核心 Web 链路回归项目",
        },
    )
    assert create_response.status_code == 201
    created = create_response.json()["data"]
    assert created["name"] == "Web 应用回归"
    assert created["code"] == "web-regression"
    assert created["status"] == "active"

    project_id = created["id"]

    detail_response = client.get(f"/api/v1/projects/{project_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["data"]["id"] == project_id

    update_response = client.put(
        f"/api/v1/projects/{project_id}",
        json={
            "name": "Web 应用全量回归",
            "description": "更新后的项目描述",
            "status": "disabled",
        },
    )
    assert update_response.status_code == 200
    updated = update_response.json()["data"]
    assert updated["name"] == "Web 应用全量回归"
    assert updated["status"] == "disabled"

    status_response = client.patch(
        f"/api/v1/projects/{project_id}/status",
        json={"status": "archived"},
    )
    assert status_response.status_code == 200
    assert status_response.json()["data"]["status"] == "archived"

    delete_response = client.delete(f"/api/v1/projects/{project_id}")
    assert delete_response.status_code == 200
    assert delete_response.json() == {"code": 0, "message": "ok", "data": None}

    missing_response = client.get(f"/api/v1/projects/{project_id}")
    assert missing_response.status_code == 404
    assert missing_response.json()["message"] == "project not found"


def test_project_list_supports_pagination_search_and_status(client: TestClient) -> None:
    projects = [
        {"name": "Web 应用回归", "code": "web-regression", "status": "active"},
        {"name": "交易链路", "code": "trade-flow", "status": "active"},
        {"name": "会员中心", "code": "member-center", "status": "disabled"},
    ]

    for payload in projects:
        response = client.post("/api/v1/projects", json=payload)
        assert response.status_code == 201

    search_response = client.get("/api/v1/projects", params={"keyword": "Web"})
    assert search_response.status_code == 200
    search_data = search_response.json()["data"]
    assert search_data["total"] == 1
    assert search_data["items"][0]["code"] == "web-regression"

    status_response = client.get("/api/v1/projects", params={"status": "active", "page_size": 1})
    assert status_response.status_code == 200
    status_data = status_response.json()["data"]
    assert status_data["total"] == 2
    assert status_data["page"] == 1
    assert status_data["page_size"] == 1
    assert len(status_data["items"]) == 1


def test_project_code_must_be_unique(client: TestClient) -> None:
    payload = {"name": "Web 应用回归", "code": "web-regression"}
    first_response = client.post("/api/v1/projects", json=payload)
    assert first_response.status_code == 201

    duplicate_response = client.post(
        "/api/v1/projects",
        json={"name": "重复项目", "code": "web-regression"},
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "code": 40901,
        "message": "project code already exists",
        "data": None,
    }


def test_project_api_requires_auth() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/projects")

    assert response.status_code == 401
    assert response.json() == {"code": 40100, "message": "not authenticated", "data": None}


def test_project_module_crud_flow(client: TestClient) -> None:
    project_response = client.post(
        "/api/v1/projects",
        json={"name": "模块项目", "code": "module-project"},
    )
    project_id = project_response.json()["data"]["id"]

    create_response = client.post(
        f"/api/v1/projects/{project_id}/modules",
        json={"name": "登录模块", "code": "auth", "sort_order": 10},
    )
    assert create_response.status_code == 201
    module = create_response.json()["data"]
    assert module["name"] == "登录模块"
    assert module["code"] == "auth"
    assert module["sort_order"] == 10

    module_id = module["id"]

    list_response = client.get(f"/api/v1/projects/{project_id}/modules")
    assert list_response.status_code == 200
    assert len(list_response.json()["data"]) == 1

    update_response = client.put(
        f"/api/v1/projects/{project_id}/modules/{module_id}",
        json={"name": "登录注册模块", "sort_order": 20},
    )
    assert update_response.status_code == 200
    assert update_response.json()["data"]["name"] == "登录注册模块"
    assert update_response.json()["data"]["sort_order"] == 20

    delete_response = client.delete(f"/api/v1/projects/{project_id}/modules/{module_id}")
    assert delete_response.status_code == 200

    after_delete_response = client.get(f"/api/v1/projects/{project_id}/modules")
    assert after_delete_response.status_code == 200
    assert after_delete_response.json()["data"] == []


def test_project_module_code_must_be_unique_in_project(client: TestClient) -> None:
    project_response = client.post(
        "/api/v1/projects",
        json={"name": "模块唯一性项目", "code": "module-unique-project"},
    )
    project_id = project_response.json()["data"]["id"]

    first_response = client.post(
        f"/api/v1/projects/{project_id}/modules",
        json={"name": "登录模块", "code": "auth"},
    )
    assert first_response.status_code == 201

    duplicate_response = client.post(
        f"/api/v1/projects/{project_id}/modules",
        json={"name": "重复登录模块", "code": "auth"},
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "code": 40902,
        "message": "project module code already exists",
        "data": None,
    }


def test_project_member_crud_flow(client: TestClient) -> None:
    project_response = client.post(
        "/api/v1/projects",
        json={"name": "成员项目", "code": "member-project"},
    )
    project_id = project_response.json()["data"]["id"]

    create_response = client.post(
        f"/api/v1/projects/{project_id}/members",
        json={
            "username": "qa01",
            "display_name": "测试工程师 01",
            "email": "qa01@example.test",
            "role_in_project": "tester",
        },
    )
    assert create_response.status_code == 201
    member = create_response.json()["data"]
    assert member["username"] == "qa01"
    assert member["display_name"] == "测试工程师 01"
    assert member["role_in_project"] == "tester"

    member_id = member["id"]

    list_response = client.get(f"/api/v1/projects/{project_id}/members")
    assert list_response.status_code == 200
    assert len(list_response.json()["data"]) == 1

    update_response = client.put(
        f"/api/v1/projects/{project_id}/members/{member_id}",
        json={"role_in_project": "owner"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["data"]["role_in_project"] == "owner"

    delete_response = client.delete(f"/api/v1/projects/{project_id}/members/{member_id}")
    assert delete_response.status_code == 200

    after_delete_response = client.get(f"/api/v1/projects/{project_id}/members")
    assert after_delete_response.status_code == 200
    assert after_delete_response.json()["data"] == []


def test_project_member_must_be_unique_in_project(client: TestClient) -> None:
    project_response = client.post(
        "/api/v1/projects",
        json={"name": "成员唯一性项目", "code": "member-unique-project"},
    )
    project_id = project_response.json()["data"]["id"]

    first_response = client.post(
        f"/api/v1/projects/{project_id}/members",
        json={"username": "qa02", "role_in_project": "tester"},
    )
    assert first_response.status_code == 201

    duplicate_response = client.post(
        f"/api/v1/projects/{project_id}/members",
        json={"username": "qa02", "role_in_project": "owner"},
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "code": 40903,
        "message": "project member already exists",
        "data": None,
    }
