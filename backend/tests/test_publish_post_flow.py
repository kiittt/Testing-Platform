import json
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
        client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"}),
    )
    return {"Authorization": f"Bearer {data['access_token']}"}


def request_json(request: httpx.Request) -> dict:
    return json.loads(request.content.decode())


def test_publish_post_then_return_discover_home_flow(
    client: TestClient,
    session_factory: async_sessionmaker[AsyncSession],
) -> None:
    headers = auth_headers(client)
    project = assert_success(
        client.post(
            "/api/v1/projects",
            headers=headers,
            json={"name": "SeaMe 发帖链路", "code": "seame-publish-post"},
        ),
        status_code=201,
    )
    project_id = project["id"]

    module = assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/modules",
            headers=headers,
            json={"name": "发帖模块", "code": "post", "sort_order": 1},
        ),
        status_code=201,
    )

    environment = assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/environments",
            headers=headers,
            json={
                "name": "SeaMe QA",
                "code": "qa",
                "base_url": "https://seame-web.qa.seame.dev",
                "status": "active",
            },
        ),
        status_code=201,
    )
    environment_id = environment["id"]

    for variable in [
        {"key": "SEAME_TOKEN", "value": "test-seame-token", "is_secret": True},
        {"key": "DEVICE_ID", "value": "test-device-id", "is_secret": False},
        {"key": "SITE_ID", "value": "d4mm4b5e878c738hp1i0", "is_secret": False},
        {
            "key": "COVER_URL",
            "value": "https://cdn.seame.dev/temp-convert-webp/webp/check/product-image/demo.webp",
            "is_secret": False,
        },
    ]:
        assert_success(
            client.post(
                f"/api/v1/projects/{project_id}/environments/{environment_id}/variables",
                headers=headers,
                json=variable,
            ),
            status_code=201,
        )

    test_case = assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/cases",
            headers=headers,
            json={
                "name": "发帖后回到首页",
                "module_id": module["id"],
                "case_type": "api",
                "priority": "P0",
                "status": "active",
                "tags": ["publish-post", "discover", "api-md"],
            },
        ),
        status_code=201,
    )
    case_id = test_case["id"]

    common_headers = {
        "Cookie": "SeameToken={{SEAME_TOKEN}}; deviceId={{DEVICE_ID}}",
        "seame-device-id": "{{DEVICE_ID}}",
        "seame-language": "zh-CN",
        "seame-plat": "web",
        "x-site": "{{SITE_ID}}",
    }

    steps = [
        {
            "step_order": 1,
            "name": "获取图片上传预签名",
            "config": {
                "method": "POST",
                "url": "/api/v1/source/small/upload-pre",
                "headers": common_headers,
                "body": {
                    "file_type": "image/webp",
                    "file_name": "1f6784d9_high.webp",
                    "file_size": 7704,
                    "resource_type": 9,
                    "hash_val": "4752136631de5aa3e39137eb1b0010dc7434940786b18edd8dc13d433c7efcb7",
                    "chunk_size_mb": 10,
                },
            },
            "assertion": {
                "status_code": 200,
                "jsonpath": {"$.code": 0, "$.data.upload_id": "upload-demo-id"},
                "extract": {"upload_url": "$.data.upload_url"},
            },
        },
        {
            "step_order": 2,
            "name": "根据图片生成标题",
            "config": {
                "method": "POST",
                "url": "/api/v1/post/post/img-transfer-title",
                "headers": common_headers,
                "body": {"cover_url": "{{COVER_URL}}"},
            },
            "assertion": {
                "status_code": 200,
                "jsonpath": {"$.code": 0},
                "extract": {"generated_title": "$.data.title"},
            },
        },
        {
            "step_order": 3,
            "name": "创建帖子",
            "config": {
                "method": "POST",
                "url": "/api/v1/post/post/create",
                "headers": common_headers,
                "body": {
                    "title": "{{generated_title}}",
                    "detail": "哈哈哈哈",
                    "draft_id": "",
                    "id": "",
                    "can_pay": True,
                    "can_open": True,
                    "scene_type": 0,
                    "post_type": 0,
                    "image": [{"url": "{{COVER_URL}}", "width": 493, "height": 493}],
                },
            },
            "assertion": {
                "status_code": 200,
                "jsonpath": {"$.code": 0},
                "extract": {"post_id": "$.data.post_id"},
            },
        },
        {
            "step_order": 4,
            "name": "回到首页查询帖子流",
            "config": {
                "method": "GET",
                "url": "/api/v1/post/post/tag/post",
                "headers": common_headers,
                "query": {
                    "page": 1,
                    "page_size": 30,
                    "tag": "",
                    "post_id": "{{post_id}}",
                    "has_related": "false",
                },
            },
            "assertion": {
                "status_code": 200,
                "jsonpath": {
                    "$.code": 0,
                    "$.data.items[0].id": "post-demo-id",
                    "$.data.items[0].title": "1111",
                },
            },
        },
        {
            "step_order": 5,
            "name": "查询帖子详情",
            "config": {
                "method": "GET",
                "url": "/api/v1/post/post/detail",
                "headers": common_headers,
                "query": {"post_id": "{{post_id}}"},
            },
            "assertion": {
                "status_code": 200,
                "jsonpath": {
                    "$.code": 0,
                    "$.data.id": "post-demo-id",
                    "$.data.detail": "哈哈哈哈",
                },
            },
        },
    ]

    for step in steps:
        assert_success(
            client.post(
                f"/api/v1/projects/{project_id}/cases/{case_id}/steps",
                headers=headers,
                json={
                    "step_order": step["step_order"],
                    "step_type": "api",
                    "name": step["name"],
                    "config": step["config"],
                    "assertion": step["assertion"],
                },
            ),
            status_code=201,
        )

    suite = assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/suites",
            headers=headers,
            json={
                "name": "发帖回首页冒烟套件",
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

    run = assert_success(
        client.post(
            f"/api/v1/projects/{project_id}/runs",
            headers=headers,
            json={"suite_id": suite_id, "environment_id": environment_id},
        ),
        status_code=201,
    )
    run_id = run["id"]
    run_case_id = run["cases"][0]["id"]

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["seame-device-id"] == "test-device-id"
        assert "SeameToken=test-seame-token" in request.headers["cookie"]

        if request.url.path == "/api/v1/source/small/upload-pre":
            payload = request_json(request)
            assert payload["file_type"] == "image/webp"
            assert payload["resource_type"] == 9
            return httpx.Response(
                200,
                json={
                    "code": 0,
                    "data": {
                        "upload_id": "upload-demo-id",
                        "upload_url": "https://upload.example.test/demo",
                    },
                },
                request=request,
            )
        if request.url.path == "/api/v1/post/post/img-transfer-title":
            payload = request_json(request)
            assert payload["cover_url"].endswith("demo.webp")
            return httpx.Response(
                200,
                json={"code": 0, "data": {"title": "1111"}},
                request=request,
            )
        if request.url.path == "/api/v1/post/post/create":
            payload = request_json(request)
            assert payload["title"] == "1111"
            assert payload["detail"] == "哈哈哈哈"
            assert payload["image"][0]["url"].endswith("demo.webp")
            return httpx.Response(
                200,
                json={"code": 0, "data": {"post_id": "post-demo-id"}},
                request=request,
            )
        if request.url.path == "/api/v1/post/post/tag/post":
            assert request.url.params["post_id"] == "post-demo-id"
            assert request.url.params["has_related"] == "false"
            return httpx.Response(
                200,
                json={
                    "code": 0,
                    "data": {
                        "items": [
                            {
                                "id": "post-demo-id",
                                "title": "1111",
                                "detail": "哈哈哈哈",
                            },
                        ],
                    },
                },
                request=request,
            )
        if request.url.path == "/api/v1/post/post/detail":
            assert request.url.params["post_id"] == "post-demo-id"
            return httpx.Response(
                200,
                json={
                    "code": 0,
                    "data": {"id": "post-demo-id", "title": "1111", "detail": "哈哈哈哈"},
                },
                request=request,
            )
        return httpx.Response(404, json={"code": 404, "message": "not found"}, request=request)

    async def execute_and_read() -> tuple[dict, list[dict], list[dict]]:
        async with session_factory() as session:
            async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http_client:
                executed = await execute_test_run(session, UUID(run_id), client=http_client)
            detail = assert_success(
                client.get(f"/api/v1/projects/{project_id}/runs/{run_id}", headers=headers),
            )
            logs = assert_success(
                client.get(f"/api/v1/projects/{project_id}/runs/{run_id}/logs", headers=headers),
            )
            run_steps = assert_success(
                client.get(
                    f"/api/v1/projects/{project_id}/runs/{run_id}/cases/{run_case_id}/steps",
                    headers=headers,
                ),
            )
            assert executed.status == "passed"
            return detail, logs, run_steps

    detail, logs, run_steps = anyio.run(execute_and_read)

    assert detail["status"] == "passed"
    assert detail["cases"][0]["status"] == "passed"
    assert [step["status"] for step in run_steps] == ["passed"] * 5
    assert [log["message"] for log in logs] == [
        "test run created",
        "test run started",
        "test case started",
        "test case passed",
        "test run finished",
    ]
    assert run_steps[2]["request_snapshot"]["body"]["title"] == "1111"
    assert run_steps[3]["request_snapshot"]["query"]["post_id"] == "post-demo-id"
    assert run_steps[4]["response_snapshot"]["body"]["data"]["detail"] == "哈哈哈哈"
