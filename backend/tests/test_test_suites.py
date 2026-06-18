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


def create_project(client: TestClient, code: str = "suite-project") -> str:
    response = client.post("/api/v1/projects", json={"name": "套件项目", "code": code})
    assert response.status_code == 201
    return response.json()["data"]["id"]


def create_case(client: TestClient, project_id: str, name: str = "登录接口成功") -> str:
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
            "schedule_enabled": True,
            "cron_expr": "0 9 * * *",
            "status": "active",
        },
    )
    assert response.status_code == 201
    return response.json()["data"]["id"]


def test_test_suite_crud_flow(client: TestClient) -> None:
    project_id = create_project(client)

    create_response = client.post(
        f"/api/v1/projects/{project_id}/suites",
        json={
            "name": "冒烟测试",
            "suite_type": "smoke",
            "priority": "P0",
            "schedule_enabled": True,
            "cron_expr": "0 9 * * *",
            "status": "active",
        },
    )
    assert create_response.status_code == 201
    created = create_response.json()["data"]
    assert created["name"] == "冒烟测试"
    assert created["suite_type"] == "smoke"
    assert created["priority"] == "P0"
    assert created["schedule_enabled"] is True
    assert created["cron_expr"] == "0 9 * * *"
    assert created["status"] == "active"

    suite_id = created["id"]

    detail_response = client.get(f"/api/v1/projects/{project_id}/suites/{suite_id}")
    assert detail_response.status_code == 200
    assert detail_response.json()["data"]["id"] == suite_id

    update_response = client.put(
        f"/api/v1/projects/{project_id}/suites/{suite_id}",
        json={
            "name": "核心冒烟测试",
            "suite_type": "regression",
            "priority": "P1",
            "schedule_enabled": False,
            "cron_expr": None,
        },
    )
    assert update_response.status_code == 200
    updated = update_response.json()["data"]
    assert updated["name"] == "核心冒烟测试"
    assert updated["suite_type"] == "regression"
    assert updated["priority"] == "P1"
    assert updated["schedule_enabled"] is False
    assert updated["cron_expr"] is None

    status_response = client.patch(
        f"/api/v1/projects/{project_id}/suites/{suite_id}/status",
        json={"status": "disabled"},
    )
    assert status_response.status_code == 200
    assert status_response.json()["data"]["status"] == "disabled"

    delete_response = client.delete(f"/api/v1/projects/{project_id}/suites/{suite_id}")
    assert delete_response.status_code == 200
    assert delete_response.json() == {"code": 0, "message": "ok", "data": None}

    missing_response = client.get(f"/api/v1/projects/{project_id}/suites/{suite_id}")
    assert missing_response.status_code == 404


def test_test_suite_list_supports_filters(client: TestClient) -> None:
    project_id = create_project(client)
    suites = [
        {"name": "冒烟测试", "suite_type": "smoke", "priority": "P0", "status": "active"},
        {
            "name": "订单回归测试",
            "suite_type": "regression",
            "priority": "P1",
            "status": "active",
        },
        {"name": "禁用测试集", "suite_type": "custom", "priority": "P2", "status": "disabled"},
    ]

    for payload in suites:
        response = client.post(f"/api/v1/projects/{project_id}/suites", json=payload)
        assert response.status_code == 201

    search_response = client.get(
        f"/api/v1/projects/{project_id}/suites",
        params={"keyword": "冒烟", "suite_type": "smoke"},
    )
    assert search_response.status_code == 200
    search_data = search_response.json()["data"]
    assert search_data["total"] == 1
    assert search_data["items"][0]["name"] == "冒烟测试"

    status_response = client.get(
        f"/api/v1/projects/{project_id}/suites",
        params={"status": "active", "priority": "P1", "page_size": 1},
    )
    assert status_response.status_code == 200
    status_data = status_response.json()["data"]
    assert status_data["total"] == 1
    assert status_data["page"] == 1
    assert status_data["page_size"] == 1
    assert status_data["items"][0]["name"] == "订单回归测试"


def test_test_suite_case_binding_order_update_and_remove(client: TestClient) -> None:
    project_id = create_project(client)
    suite_id = create_suite(client, project_id)
    login_case_id = create_case(client, project_id, name="登录接口成功")
    order_case_id = create_case(client, project_id, name="订单创建流程")

    first_response = client.post(
        f"/api/v1/projects/{project_id}/suites/{suite_id}/cases",
        json={"case_id": login_case_id, "run_order": 2, "enabled": True},
    )
    assert first_response.status_code == 201
    first_suite_case = first_response.json()["data"]
    assert first_suite_case["case_id"] == login_case_id
    assert first_suite_case["run_order"] == 2
    assert first_suite_case["enabled"] is True
    assert first_suite_case["case"]["name"] == "登录接口成功"

    second_response = client.post(
        f"/api/v1/projects/{project_id}/suites/{suite_id}/cases",
        json={"case_id": order_case_id, "run_order": 1, "enabled": True},
    )
    assert second_response.status_code == 201

    list_response = client.get(f"/api/v1/projects/{project_id}/suites/{suite_id}/cases")
    assert list_response.status_code == 200
    suite_cases = list_response.json()["data"]
    assert [item["case"]["name"] for item in suite_cases] == ["订单创建流程", "登录接口成功"]

    suite_case_id = first_suite_case["id"]
    update_response = client.put(
        f"/api/v1/projects/{project_id}/suites/{suite_id}/cases/{suite_case_id}",
        json={"run_order": 1, "enabled": False},
    )
    assert update_response.status_code == 200
    updated = update_response.json()["data"]
    assert updated["run_order"] == 1
    assert updated["enabled"] is False

    delete_response = client.delete(
        f"/api/v1/projects/{project_id}/suites/{suite_id}/cases/{suite_case_id}",
    )
    assert delete_response.status_code == 200

    after_delete_response = client.get(f"/api/v1/projects/{project_id}/suites/{suite_id}/cases")
    assert after_delete_response.status_code == 200
    assert [item["case_id"] for item in after_delete_response.json()["data"]] == [order_case_id]

    recreate_response = client.post(
        f"/api/v1/projects/{project_id}/suites/{suite_id}/cases",
        json={"case_id": login_case_id, "run_order": 3, "enabled": True},
    )
    assert recreate_response.status_code == 201


def test_test_suite_case_rejects_duplicate_active_case(client: TestClient) -> None:
    project_id = create_project(client)
    suite_id = create_suite(client, project_id)
    case_id = create_case(client, project_id)

    first_response = client.post(
        f"/api/v1/projects/{project_id}/suites/{suite_id}/cases",
        json={"case_id": case_id, "run_order": 1},
    )
    assert first_response.status_code == 201

    duplicate_response = client.post(
        f"/api/v1/projects/{project_id}/suites/{suite_id}/cases",
        json={"case_id": case_id, "run_order": 2},
    )
    assert duplicate_response.status_code == 409
    assert duplicate_response.json() == {
        "code": 40907,
        "message": "test suite case already exists",
        "data": None,
    }


def test_test_suite_case_requires_case_in_same_project(client: TestClient) -> None:
    project_id = create_project(client)
    other_project_id = create_project(client, code="other-suite-project")
    suite_id = create_suite(client, project_id)
    other_case_id = create_case(client, other_project_id)

    response = client.post(
        f"/api/v1/projects/{project_id}/suites/{suite_id}/cases",
        json={"case_id": other_case_id, "run_order": 1},
    )

    assert response.status_code == 404
    assert response.json()["message"] == "test case not found"


def test_test_suite_api_requires_auth() -> None:
    client = TestClient(app)

    response = client.get("/api/v1/projects/00000000-0000-0000-0000-000000000000/suites")

    assert response.status_code == 401
    assert response.json() == {"code": 40100, "message": "not authenticated", "data": None}
