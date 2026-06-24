import asyncio
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

import app.models  # noqa: F401
from app.core.config import settings
from app.db.base import Base
from app.models.environment import Environment, EnvironmentVariable
from app.models.project import Project, ProjectModule
from app.models.test_case import TestCase, TestCaseStep
from app.models.test_suite import TestSuite, TestSuiteCase

PROJECT_CODE = "seame-publish-post"
MODULE_CODE = "post"
ENVIRONMENT_CODE = "qa"
CASE_NAME = "发帖后回到首页"
SUITE_NAME = "发帖回首页冒烟套件"


COMMON_HEADERS = {
    "Cookie": "SeameToken={{SEAME_TOKEN}}; deviceId={{DEVICE_ID}}",
    "seame-device-id": "{{DEVICE_ID}}",
    "seame-language": "zh-CN",
    "seame-plat": "web",
    "x-site": "{{SITE_ID}}",
}


STEPS = [
    {
        "step_order": 1,
        "name": "获取图片上传预签名",
        "config": {
            "method": "POST",
            "url": "/api/v1/source/small/upload-pre",
            "headers": COMMON_HEADERS,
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
            "jsonpath": {"$.code": 0},
            "extract": {"upload_url": "$.data.upload_url"},
        },
    },
    {
        "step_order": 2,
        "name": "根据图片生成标题",
        "config": {
            "method": "POST",
            "url": "/api/v1/post/post/img-transfer-title",
            "headers": COMMON_HEADERS,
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
            "headers": COMMON_HEADERS,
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
            "headers": COMMON_HEADERS,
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
            "jsonpath": {"$.code": 0},
        },
    },
    {
        "step_order": 5,
        "name": "查询帖子详情",
        "config": {
            "method": "GET",
            "url": "/api/v1/post/post/detail",
            "headers": COMMON_HEADERS,
            "query": {"post_id": "{{post_id}}"},
        },
        "assertion": {
            "status_code": 200,
            "jsonpath": {"$.code": 0},
        },
    },
]


async def get_or_create_project(session) -> Project:
    project = await session.scalar(
        select(Project).where(Project.code == PROJECT_CODE, Project.deleted_at.is_(None)),
    )
    if project is None:
        project = Project(
            name="SeaMe 发帖链路",
            code=PROJECT_CODE,
            description="从 api.md 抽取的发帖后回到首页 API 主链路",
            status="active",
        )
        session.add(project)
        await session.flush()
    else:
        project.name = "SeaMe 发帖链路"
        project.description = "从 api.md 抽取的发帖后回到首页 API 主链路"
        project.status = "active"
    return project


async def get_or_create_module(session, project_id: UUID) -> ProjectModule:
    module = await session.scalar(
        select(ProjectModule).where(
            ProjectModule.project_id == project_id,
            ProjectModule.code == MODULE_CODE,
            ProjectModule.deleted_at.is_(None),
        ),
    )
    if module is None:
        module = ProjectModule(
            project_id=project_id,
            name="发帖模块",
            code=MODULE_CODE,
            sort_order=1,
        )
        session.add(module)
        await session.flush()
    else:
        module.name = "发帖模块"
        module.sort_order = 1
    return module


async def get_or_create_environment(session, project_id: UUID) -> Environment:
    environment = await session.scalar(
        select(Environment).where(
            Environment.project_id == project_id,
            Environment.code == ENVIRONMENT_CODE,
            Environment.deleted_at.is_(None),
        ),
    )
    if environment is None:
        environment = Environment(
            project_id=project_id,
            name="SeaMe QA",
            code=ENVIRONMENT_CODE,
            base_url="https://seame-web.qa.seame.dev",
            description="SeaMe QA API 环境",
            status="active",
        )
        session.add(environment)
        await session.flush()
    else:
        environment.name = "SeaMe QA"
        environment.base_url = "https://seame-web.qa.seame.dev"
        environment.description = "SeaMe QA API 环境"
        environment.status = "active"
    return environment


async def upsert_environment_variables(session, environment_id: UUID) -> None:
    variables = [
        {
            "key": "SEAME_TOKEN",
            "value": "replace-with-valid-seame-token",
            "is_secret": True,
            "description": "SeaMe 登录态 Token，占位值需替换",
        },
        {
            "key": "DEVICE_ID",
            "value": "replace-with-device-id",
            "is_secret": False,
            "description": "请求头 seame-device-id",
        },
        {
            "key": "SITE_ID",
            "value": "d4mm4b5e878c738hp1i0",
            "is_secret": False,
            "description": "请求头 x-site",
        },
        {
            "key": "COVER_URL",
            "value": "https://cdn.seame.dev/temp-convert-webp/webp/check/product-image/demo.webp",
            "is_secret": False,
            "description": "发帖封面图 URL",
        },
    ]
    for payload in variables:
        variable = await session.scalar(
            select(EnvironmentVariable).where(
                EnvironmentVariable.environment_id == environment_id,
                EnvironmentVariable.key == payload["key"],
                EnvironmentVariable.deleted_at.is_(None),
            ),
        )
        if variable is None:
            session.add(EnvironmentVariable(environment_id=environment_id, **payload))
        else:
            variable.value = payload["value"]
            variable.is_secret = payload["is_secret"]
            variable.description = payload["description"]


async def get_or_create_case(session, project_id: UUID, module_id: UUID) -> TestCase:
    test_case = await session.scalar(
        select(TestCase).where(
            TestCase.project_id == project_id,
            TestCase.name == CASE_NAME,
            TestCase.deleted_at.is_(None),
        ),
    )
    if test_case is None:
        test_case = TestCase(
            project_id=project_id,
            module_id=module_id,
            name=CASE_NAME,
            case_type="api",
            priority="P0",
            status="active",
            tags=["publish-post", "discover", "api-md"],
            description="发帖成功后回到首页，并校验首页帖子流和帖子详情接口。",
        )
        session.add(test_case)
        await session.flush()
    else:
        test_case.module_id = module_id
        test_case.case_type = "api"
        test_case.priority = "P0"
        test_case.status = "active"
        test_case.tags = ["publish-post", "discover", "api-md"]
        test_case.description = "发帖成功后回到首页，并校验首页帖子流和帖子详情接口。"
    return test_case


async def replace_case_steps(session, case_id: UUID) -> None:
    existing_steps = await session.scalars(
        select(TestCaseStep).where(TestCaseStep.case_id == case_id),
    )
    for step in existing_steps:
        await session.delete(step)
    await session.flush()

    for payload in STEPS:
        session.add(
            TestCaseStep(
                case_id=case_id,
                step_order=payload["step_order"],
                step_type="api",
                name=payload["name"],
                config=payload["config"],
                assertion=payload["assertion"],
            ),
        )
    await session.flush()


async def get_or_create_suite(session, project_id: UUID, case_id: UUID) -> TestSuite:
    suite = await session.scalar(
        select(TestSuite).where(
            TestSuite.project_id == project_id,
            TestSuite.name == SUITE_NAME,
            TestSuite.deleted_at.is_(None),
        ),
    )
    if suite is None:
        suite = TestSuite(
            project_id=project_id,
            name=SUITE_NAME,
            suite_type="smoke",
            priority="P0",
            schedule_enabled=False,
            status="active",
        )
        session.add(suite)
        await session.flush()
    else:
        suite.suite_type = "smoke"
        suite.priority = "P0"
        suite.schedule_enabled = False
        suite.status = "active"

    suite_case = await session.scalar(
        select(TestSuiteCase).where(
            TestSuiteCase.suite_id == suite.id,
            TestSuiteCase.case_id == case_id,
            TestSuiteCase.deleted_at.is_(None),
        ),
    )
    if suite_case is None:
        session.add(TestSuiteCase(suite_id=suite.id, case_id=case_id, run_order=1, enabled=True))
    else:
        suite_case.run_order = 1
        suite_case.enabled = True
    return suite


async def main() -> None:
    engine = create_async_engine(settings.database_url, pool_pre_ping=True)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    async with session_factory() as session:
        project = await get_or_create_project(session)
        module = await get_or_create_module(session, project.id)
        environment = await get_or_create_environment(session, project.id)
        await upsert_environment_variables(session, environment.id)
        test_case = await get_or_create_case(session, project.id, module.id)
        await replace_case_steps(session, test_case.id)
        suite = await get_or_create_suite(session, project.id, test_case.id)
        await session.commit()

        print("Seeded SeaMe publish flow:")
        print(f"  project: {project.name} ({project.code}) {project.id}")
        print(f"  module: {module.name} ({module.code}) {module.id}")
        print(f"  environment: {environment.name} ({environment.code}) {environment.id}")
        print(f"  test case: {test_case.name} {test_case.id}")
        print(f"  suite: {suite.name} {suite.id}")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
