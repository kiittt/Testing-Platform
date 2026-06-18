# 自动化测试平台技术栈设计

## 1. 项目定位

本项目是一个自动化测试工具平台，面向 QA、测试开发、研发团队，支持：

- 项目与模块管理
- 自动化用例维护
- 测试套件编排
- 手动/定时/CI 触发执行
- 接口自动化
- UI 自动化
- Mock 接口管理
- 多环境变量管理
- 执行日志与测试报告
- 用户、角色、权限管理

整体采用前后端分离架构：

```text
Vue 前端
  ↓ HTTP / WebSocket
FastAPI 后端
  ↓
PostgreSQL / Redis / Celery Worker / pytest / Playwright
```

## 2. 总体技术栈

| 层级 | 技术 | 用途 |
|---|---|---|
| 前端框架 | Vue 3 | 前端应用框架 |
| 前端语言 | TypeScript | 类型约束，提高可维护性 |
| 构建工具 | Vite | 前端开发与构建 |
| 路由 | Vue Router | 菜单、页面、详情路由 |
| 状态管理 | Pinia | 用户、权限、环境、执行状态 |
| UI 组件库 | Element Plus | 后台管理 UI 组件 |
| 请求库 | Axios | 调用后端 API |
| 图表 | ECharts | 报告趋势、通过率图表 |
| 代码编辑器 | Monaco Editor | Mock JSON、断言、脚本编辑 |
| 后端框架 | FastAPI | REST API、OpenAPI 文档 |
| 后端语言 | Python 3.12+ | 服务端开发 |
| 数据校验 | Pydantic v2 | 请求/响应模型校验 |
| ORM | SQLAlchemy 2.x | 数据库 ORM |
| 迁移工具 | Alembic | 数据库版本迁移 |
| 数据库 | PostgreSQL | 主业务数据存储 |
| 缓存 | Redis | 任务状态、实时日志、锁 |
| 异步任务 | Celery | 自动化任务执行 |
| 定时任务 | Celery Beat / APScheduler | 定时执行测试套件 |
| 接口测试 | pytest + httpx | API 自动化执行 |
| UI 测试 | Playwright Python | Web UI 自动化执行 |
| 报告 | Allure / 自研报告 | 测试报告生成 |
| 部署 | Docker Compose | 本地/测试环境部署 |
| 反向代理 | Nginx | 前端静态资源与 API 转发 |

## 3. 前端技术栈

### 3.1 核心选型

```text
Vue 3 + TypeScript + Vite + Vue Router + Pinia + Element Plus
```

### 3.2 依赖建议

| 依赖 | 作用 |
|---|---|
| `vue` | 前端框架 |
| `typescript` | 类型系统 |
| `vite` | 构建工具 |
| `vue-router` | 路由 |
| `pinia` | 状态管理 |
| `element-plus` | UI 组件库 |
| `axios` | HTTP 请求 |
| `echarts` | 图表 |
| `@vueuse/core` | 常用组合式工具 |
| `monaco-editor` | JSON/脚本编辑器 |
| `dayjs` | 时间处理 |
| `lodash-es` | 工具函数 |

### 3.3 前端目录结构建议

```text
frontend/
  src/
    api/
      project.ts
      case.ts
      suite.ts
      run.ts
      mock.ts
      environment.ts
      user.ts
    assets/
    components/
      BaseTable/
      JsonEditor/
      RunStatusTag/
      PermissionButton/
    layouts/
      MainLayout.vue
    router/
      index.ts
      routes.ts
    stores/
      user.ts
      permission.ts
      environment.ts
      run.ts
    views/
      dashboard/
      project/
      case/
      suite/
      execution/
      mock/
      report/
      environment/
      system/
    utils/
      request.ts
      auth.ts
      format.ts
    App.vue
    main.ts
  package.json
  vite.config.ts
  tsconfig.json
```

### 3.4 前端页面模块

| 页面 | 说明 |
|---|---|
| 工作台 | 总览指标、最近执行、失败队列 |
| 项目管理 | 项目、模块、成员 |
| 用例库 | API/UI 用例、步骤、断言 |
| 测试套件 | 套件编排、用例顺序、定时配置 |
| 执行中心 | 手动执行、实时日志、运行状态 |
| Mock 管理 | Mock 接口、匹配规则、响应模板 |
| 测试报告 | 执行报告、趋势图、失败分析 |
| 环境管理 | 域名、变量、Header、Token |
| 系统设置 | 用户、角色、权限、审计日志 |

### 3.5 前端状态管理

建议拆分以下 Pinia Store：

| Store | 职责 |
|---|---|
| `useUserStore` | 用户信息、登录状态 |
| `usePermissionStore` | 菜单权限、按钮权限 |
| `useEnvironmentStore` | 当前项目、当前环境 |
| `useRunStore` | 当前执行任务、日志、进度 |
| `useLayoutStore` | 侧栏、主题、面包屑 |

## 4. 后端技术栈

### 4.1 核心选型

```text
Python 3.12 + FastAPI + Pydantic v2 + SQLAlchemy 2.x + Alembic
```

### 4.2 依赖建议

| 依赖 | 作用 |
|---|---|
| `fastapi` | Web API 框架 |
| `uvicorn` | ASGI 服务 |
| `pydantic` | 数据校验 |
| `pydantic-settings` | 配置管理 |
| `sqlalchemy` | ORM |
| `alembic` | 数据库迁移 |
| `asyncpg` | PostgreSQL 异步驱动 |
| `redis` | Redis 客户端 |
| `celery` | 异步任务 |
| `httpx` | API 测试请求 |
| `pytest` | 测试执行 |
| `pytest-asyncio` | 异步测试 |
| `playwright` | UI 自动化 |
| `python-jose` | JWT |
| `passlib[bcrypt]` | 密码哈希 |
| `loguru` | 日志 |
| `orjson` | 高性能 JSON |

### 4.3 后端目录结构建议

```text
backend/
  app/
    api/
      v1/
        endpoints/
          auth.py
          project.py
          case.py
          suite.py
          run.py
          mock.py
          environment.py
          report.py
          system.py
        router.py
    core/
      config.py
      security.py
      logging.py
      exceptions.py
    db/
      base.py
      session.py
      init_db.py
    models/
      user.py
      project.py
      test_case.py
      test_suite.py
      test_run.py
      mock.py
      environment.py
    schemas/
      user.py
      project.py
      test_case.py
      test_suite.py
      test_run.py
      mock.py
      environment.py
    services/
      project_service.py
      case_service.py
      suite_service.py
      run_service.py
      mock_service.py
    workers/
      celery_app.py
      run_tasks.py
    test_engine/
      api_runner.py
      ui_runner.py
      assertion.py
      variable_resolver.py
    main.py
  alembic/
  alembic.ini
  pyproject.toml
```

### 4.4 后端分层

| 层级 | 职责 |
|---|---|
| API Router | 接收请求、鉴权、参数校验 |
| Schema | 请求/响应 DTO |
| Service | 业务逻辑 |
| Model | SQLAlchemy 数据模型 |
| Repository 可选 | 复杂查询封装 |
| Worker | 异步任务执行 |
| Test Engine | 自动化测试执行逻辑 |

## 5. 自动化执行引擎

### 5.1 接口自动化

推荐：

```text
pytest + httpx
```

能力：

- 支持 GET/POST/PUT/PATCH/DELETE
- 支持 Header、Query、Body、Cookie
- 支持变量替换
- 支持前置/后置脚本
- 支持响应提取
- 支持 JSONPath 断言
- 支持状态码断言
- 支持响应时间断言

### 5.2 UI 自动化

推荐：

```text
Playwright Python
```

能力：

- Chromium / Firefox / WebKit
- 页面点击、输入、等待、断言
- 截图、视频、Trace
- 多浏览器并行
- Headless 执行

### 5.3 执行任务流程

```text
前端点击运行
  ↓
FastAPI 创建 test_run
  ↓
Celery 投递执行任务
  ↓
Worker 拉取套件和用例
  ↓
pytest / Playwright 执行
  ↓
写入 test_run_case / test_run_log
  ↓
WebSocket 推送日志和进度
  ↓
前端展示结果
```

## 6. 实时日志与状态推送

推荐方案：

- MVP：前端轮询 `/runs/{run_id}`
- 进阶：WebSocket 推送日志
- 高并发：Redis Stream + WebSocket Gateway

接口建议：

| 接口 | 说明 |
|---|---|
| `GET /api/v1/runs/{run_id}` | 获取执行状态 |
| `GET /api/v1/runs/{run_id}/cases` | 获取用例结果 |
| `GET /api/v1/runs/{run_id}/logs` | 获取执行日志 |
| `WS /api/v1/runs/{run_id}/ws` | 实时日志推送 |

## 7. 数据库与缓存

### 7.1 PostgreSQL

用途：

- 用户权限
- 项目模块
- 用例库
- 测试套件
- 执行记录
- Mock 配置
- 环境配置
- 测试报告

### 7.2 Redis

用途：

- 执行状态缓存
- 实时日志缓存
- Celery Broker
- 分布式锁
- 短期 token
- WebSocket 订阅消息

Redis Key 示例：

```text
test_run:{run_id}:status
test_run:{run_id}:logs
test_run:{run_id}:progress
test_suite:{suite_id}:lock
```

## 8. 权限设计

### 8.1 权限模型

使用 RBAC：

```text
用户 -> 角色 -> 权限
```

### 8.2 权限粒度

建议权限编码：

```text
project:view
project:create
project:update
project:delete
case:view
case:create
case:update
case:delete
suite:run
run:view
mock:update
system:user_manage
```

### 8.3 前后端配合

- 后端负责真实鉴权
- 前端负责菜单和按钮显示
- 所有敏感操作必须由后端再次校验权限

## 9. API 设计规范

### 9.1 RESTful 路由

```text
GET    /api/v1/projects
POST   /api/v1/projects
GET    /api/v1/projects/{id}
PUT    /api/v1/projects/{id}
DELETE /api/v1/projects/{id}

GET    /api/v1/test-cases
POST   /api/v1/test-cases
GET    /api/v1/test-cases/{id}
PUT    /api/v1/test-cases/{id}
DELETE /api/v1/test-cases/{id}

POST   /api/v1/test-suites/{id}/run
GET    /api/v1/test-runs/{id}
```

### 9.2 响应格式

```json
{
  "code": 0,
  "message": "ok",
  "data": {}
}
```

分页响应：

```json
{
  "code": 0,
  "message": "ok",
  "data": {
    "items": [],
    "total": 100,
    "page": 1,
    "page_size": 20
  }
}
```

## 10. 部署架构

### 10.1 MVP 部署

```text
Docker Compose
  ├─ frontend: Nginx + Vue dist
  ├─ backend: FastAPI + Uvicorn
  ├─ worker: Celery Worker
  ├─ postgres
  └─ redis
```

### 10.2 生产部署

```text
Nginx / Ingress
  ↓
Frontend Static
  ↓
FastAPI API Service
  ↓
PostgreSQL / Redis
  ↓
Celery Worker Pool
  ↓
Object Storage
```

## 11. Docker Compose 服务建议

```yaml
services:
  frontend:
    image: automation-platform-frontend
    ports:
      - "80:80"

  backend:
    image: automation-platform-backend
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis

  worker:
    image: automation-platform-backend
    command: celery -A app.workers.celery_app worker -l info
    depends_on:
      - backend
      - redis
      - postgres

  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: automation_platform
      POSTGRES_USER: automation
      POSTGRES_PASSWORD: automation

  redis:
    image: redis:7
```

## 12. MVP 开发优先级

### 第一阶段：基础管理

- 用户登录
- 项目管理
- 模块管理
- 环境管理
- 用例 CRUD
- 套件 CRUD
- Mock CRUD

### 第二阶段：执行能力

- 手动执行测试套件
- 执行任务状态
- 执行日志
- 用例结果
- 基础报告

### 第三阶段：增强能力

- 定时任务
- WebSocket 实时日志
- UI 自动化
- 报告趋势
- 缺陷关联
- 通知集成

### 第四阶段：工程化能力

- CI/CD Webhook
- 分布式 Worker
- 执行环境隔离
- Docker 沙箱
- 权限细化
- 审计日志

## 13. 推荐开发顺序

1. 初始化后端 FastAPI 项目
2. 初始化前端 Vue 3 项目
3. 设计数据库模型与 Alembic 迁移
4. 完成用户登录与 JWT
5. 完成项目、模块、环境 CRUD
6. 完成用例库 CRUD
7. 完成测试套件 CRUD
8. 完成执行任务表与执行接口
9. 接入 Celery Worker
10. 接入 pytest/httpx 执行接口测试
11. 接入实时日志或轮询
12. 完成测试报告页面
13. 接入 Mock 管理
14. 增加 UI 自动化能力

## 14. 代码质量工具

### 前端

| 工具 | 用途 |
|---|---|
| ESLint | 代码检查 |
| Prettier | 格式化 |
| Vitest | 单元测试 |
| Playwright | E2E 测试 |

### 后端

| 工具 | 用途 |
|---|---|
| Ruff | Python lint |
| Black | 格式化 |
| Pytest | 单元测试 |
| Mypy | 类型检查 |
| pre-commit | 提交前检查 |

## 15. 安全建议

- 密码必须使用 bcrypt 哈希
- 使用 JWT + Refresh Token
- Token、密钥、环境变量敏感值加密存储
- 后端必须校验所有权限
- Mock 接口避免暴露到生产外网
- 执行脚本要做沙箱隔离
- 上传文件限制类型和大小
- 操作审计日志不可物理删除

## 16. 最终推荐 MVP 技术组合

```text
Frontend:
Vue 3 + TypeScript + Vite + Vue Router + Pinia + Element Plus + Axios + ECharts

Backend:
Python 3.12 + FastAPI + Pydantic v2 + SQLAlchemy 2.x + Alembic

Database:
PostgreSQL + Redis

Execution:
Celery + pytest + httpx + Playwright Python

Deploy:
Docker Compose + Nginx
```
