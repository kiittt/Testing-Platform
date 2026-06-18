# 自动化测试平台

这是自动化测试平台项目的工程根目录。

当前包含：

- `frontend/`：Vue 3 + TypeScript + Vite 前端工程
- `backend/`：FastAPI 后端工程
- `docker-compose.yml`：PostgreSQL、Redis 本地依赖
- `tech-stack.md`：技术栈设计
- `database-design.md`：数据库设计
- `development-plan.md`：按天开发计划
- 根目录 `index.html`、`styles.css`、`app.js`：早期纯前端 Mock 原型

## Day 1 启动方式

### 后端

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

健康检查：

```bash
curl http://127.0.0.1:8000/api/v1/health
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

访问：

```text
http://localhost:5173
```

### 数据库和 Redis

安装 Docker 后执行：

```bash
docker compose up -d postgres redis
```

## Day 1 验证结果

- 前端依赖安装成功
- 前端生产构建成功
- 后端依赖安装成功
- 后端测试通过
- `/api/v1/health` 健康检查通过
- 当前本机未安装 Docker，`docker compose` 暂未本地验证

## Day 2 验证结果

- FastAPI 文档路径迁移到 `/api/v1/docs`
- OpenAPI 路径迁移到 `/api/v1/openapi.json`
- 新增统一响应结构 `ApiResponse`
- 新增全局异常处理
- 新增 SQLAlchemy `Base`、UUID 主键 Mixin、时间戳 Mixin
- `ruff check .` 通过
- `pytest` 通过，当前 5 个测试
- `/api/v1/health` 返回统一响应
- 404 错误返回统一响应

## Day 3 验证结果

- 新增用户权限模型：
  - `user_account`
  - `role`
  - `permission`
  - `user_role`
  - `role_permission`
- 新增项目模型：
  - `project`
  - `project_module`
  - `project_member`
- 初始化 Alembic：
  - `backend/alembic.ini`
  - `backend/alembic/env.py`
  - `backend/alembic/versions/20260617_1800_0001_initial_user_project_tables.py`
- `ruff check .` 通过
- `pytest` 通过，当前 6 个测试
- `alembic upgrade head --sql` 可生成 PostgreSQL 建表 SQL
- 当前本机未安装 Docker/PostgreSQL，真实 `alembic upgrade head` 待数据库可用后验证

## Day 4 验证结果

- 前端接入 Vue Router，根路径 `/` 自动跳转 `/dashboard`
- 前端接入 Pinia，新增布局状态和运行环境状态管理
- 前端接入 Element Plus 后台布局：
  - 左侧菜单
  - 顶部标题栏
  - 环境切换
  - 运行套件入口
  - 内容区路由视图
- 完成 9 个 MVP 一级菜单与路由页面：
  - 工作台 `/dashboard`
  - 项目管理 `/projects`
  - 用例库 `/cases`
  - 测试套件 `/suites`
  - 执行中心 `/execution`
  - Mock 管理 `/mock`
  - 测试报告 `/reports`
  - 环境管理 `/environments`
  - 系统设置 `/system`
- 保留根目录早期纯前端 Mock 原型，不影响新 Vue 工程
- `npm run lint` 通过
- `npm run build` 通过
- Playwright 验证 9 个菜单路由标题均正确，菜单数量保持 9 个
- Playwright 验证浏览器控制台无 error/warning
- 已生成桌面端和移动端验收截图：
  - `output/playwright/day4/dashboard-desktop.png`
  - `output/playwright/day4/cases-mobile.png`
- 构建时存在 Vite/Rollup 大 chunk 提示，当前由 Element Plus/ECharts 依赖体积触发，不阻塞 MVP 验收

## Day 5 验证结果

- 后端新增基础鉴权能力：
  - `POST /api/v1/auth/login`
  - `GET /api/v1/auth/me`
  - JWT 生成与校验
  - 密码哈希与校验
  - Bearer Token 依赖解析
- 后端新增本地开发默认账号：
  - 账号：`admin`
  - 密码：`admin123`
- 后端新增依赖：
  - `python-jose[cryptography]`
  - `passlib[bcrypt]`
  - `bcrypt>=3.2.0,<4.0.0`
- 前端新增登录链路：
  - 登录页 `/login`
  - Pinia 用户 Store
  - Token 本地存储
  - Axios 请求拦截器自动携带 `Authorization`
  - Axios 响应拦截器处理 `401`
  - 路由守卫控制未登录跳转
  - 顶部当前用户展示与退出登录
- `ruff check .` 通过
- `pytest` 通过，当前 13 个测试
- `npm run lint` 通过
- `npm run build` 通过
- curl 验证登录接口和当前用户接口通过
- Playwright 验证未登录访问业务页会跳转 `/login`
- Playwright 验证登录成功后进入 `/dashboard`
- Playwright 验证退出登录后清除 Token 并返回登录页
- Playwright 验证浏览器控制台无 error/warning
- 已生成验收截图：
  - `output/playwright/day5/login-page.png`
  - `output/playwright/day5/dashboard-authenticated.png`
- 当前登录用户仍使用本地开发默认账号，后续 Day 6+ 接项目管理与真实数据库时可继续迁移到 `user_account` 表

## Day 6 验证结果

- 后端新增项目管理接口：
  - `GET /api/v1/projects`
  - `POST /api/v1/projects`
  - `GET /api/v1/projects/{project_id}`
  - `PUT /api/v1/projects/{project_id}`
  - `PATCH /api/v1/projects/{project_id}/status`
  - `DELETE /api/v1/projects/{project_id}`
- 支持能力：
  - 项目分页
  - 项目名称/编码搜索
  - 项目状态过滤
  - 项目详情
  - 新增项目
  - 编辑项目
  - 状态更新
  - 软删除
  - 项目编码唯一性校验
  - 鉴权保护
- 新增后端模块：
  - `app/schemas/project.py`
  - `app/schemas/pagination.py`
  - `app/services/project.py`
  - `app/api/v1/endpoints/projects.py`
- 新增测试：
  - 项目 CRUD 流程
  - 分页、搜索、状态过滤
  - 项目编码唯一性
  - 未登录访问项目接口返回 `401`
- 新增测试依赖：
  - `aiosqlite`
  - `greenlet`
- `ruff check .` 通过
- `pytest` 通过，当前 17 个测试
- `alembic upgrade head --sql` 可生成 PostgreSQL 建表 SQL
- OpenAPI 已包含项目管理接口
- curl 验证未登录访问 `GET /api/v1/projects` 返回统一 `401`
- 当前本机未安装 Docker/PostgreSQL，真实 PostgreSQL 落库调用待数据库可用后验证；本地已通过 SQLite 内存库覆盖 CRUD 数据行为

## Day 7 验证结果

- 前端项目管理页接入真实项目接口：
  - `GET /api/v1/projects`
  - `POST /api/v1/projects`
  - `GET /api/v1/projects/{project_id}`
  - `PUT /api/v1/projects/{project_id}`
  - `PATCH /api/v1/projects/{project_id}/status`
  - `DELETE /api/v1/projects/{project_id}`
- 新增前端模块：
  - `src/api/projects.ts`
  - `src/types/project.ts`
- 重写 `src/views/project/ProjectView.vue`
- 完成功能：
  - 项目列表表格
  - 新增项目弹窗
  - 编辑项目弹窗
  - 查看项目详情抽屉
  - 删除确认
  - 搜索与分页
  - 状态标签
  - 状态快捷更新
  - 页面刷新后数据保留
- 修复前端列表请求空状态参数导致的 `422` 问题
- `npm run lint` 通过
- `npm run build` 通过
- `ruff check .` 通过
- `pytest` 通过，当前 17 个测试
- Playwright 验证完整项目 CRUD：
  - 登录后进入项目管理
  - 新增项目
  - 刷新后项目仍存在
  - 搜索项目
  - 查看详情
  - 编辑项目
  - 更新状态
  - 删除项目
  - 删除后刷新项目不再显示
- Playwright 验证浏览器控制台无 error/warning
- 已生成验收截图：
  - `output/playwright/day7/projects-list.png`
  - `output/playwright/day7/projects-mobile.png`
  - `output/playwright/day7/projects-updated.png`
  - `output/playwright/day7/projects-after-delete.png`
- 当前本机未安装 Docker/PostgreSQL，浏览器验收使用临时 SQLite 文件库 `/tmp/automation_day7.db` 验证刷新后数据保留；生产配置仍使用 `DATABASE_URL`

## Day 8 验证结果

- 后端新增项目模块管理接口：
  - `GET /api/v1/projects/{project_id}/modules`
  - `POST /api/v1/projects/{project_id}/modules`
  - `GET /api/v1/projects/{project_id}/modules/{module_id}`
  - `PUT /api/v1/projects/{project_id}/modules/{module_id}`
  - `DELETE /api/v1/projects/{project_id}/modules/{module_id}`
- 后端新增项目成员管理接口：
  - `GET /api/v1/projects/{project_id}/members`
  - `POST /api/v1/projects/{project_id}/members`
  - `GET /api/v1/projects/{project_id}/members/{member_id}`
  - `PUT /api/v1/projects/{project_id}/members/{member_id}`
  - `DELETE /api/v1/projects/{project_id}/members/{member_id}`
- 支持能力：
  - 项目模块新增、编辑、删除、列表查询
  - 项目内模块编码唯一性校验
  - 项目成员新增、角色编辑、移除、列表查询
  - 项目内成员唯一性校验
  - 新增项目成员时可复用已有用户，也可按账号创建占位用户
- 前端新增项目详情页：
  - 路由 `/projects/:projectId`
  - 项目概要信息
  - 模块 Tab
  - 成员 Tab
  - 模块新增、编辑、删除弹窗
  - 成员新增、编辑角色、移除弹窗
- 新增前端接口和类型：
  - `src/api/projects.ts`
  - `src/types/project.ts`
  - `src/views/project/ProjectDetailView.vue`
- `ruff check .` 通过
- `pytest` 通过，当前 21 个测试
- `npm run lint` 通过
- `npm run build` 通过
- curl 验证模块和成员接口通过：
  - 创建项目
  - 创建并更新模块
  - 创建并更新成员角色
  - 列表查询返回预期模块和成员
- 浏览器验证项目详情页完整流程通过：
  - 从项目列表进入详情页
  - 读取项目概要、模块列表和成员列表
  - 新增、编辑、删除模块
  - 新增成员、编辑成员角色、移除成员
  - 刷新详情页后既有模块和成员仍存在
  - 浏览器控制台无 error/warning
- 已生成验收截图：
  - `output/playwright/day8/project-detail-modules.png`
  - `output/playwright/day8/project-detail-members.png`
- 当前本机未安装 Docker/PostgreSQL，第 8 天接口与浏览器验收使用临时 SQLite 文件库 `/tmp/automation_day8.db`；生产配置仍使用 `DATABASE_URL`

## Day 9 验证结果

- 后端新增环境管理数据模型：
  - `environment`
  - `environment_variable`
- 新增 Alembic 迁移：
  - `backend/alembic/versions/20260618_0900_0002_environment_tables.py`
- 后端新增环境管理接口：
  - `GET /api/v1/projects/{project_id}/environments`
  - `POST /api/v1/projects/{project_id}/environments`
  - `GET /api/v1/projects/{project_id}/environments/{environment_id}`
  - `PUT /api/v1/projects/{project_id}/environments/{environment_id}`
  - `PATCH /api/v1/projects/{project_id}/environments/{environment_id}/status`
  - `DELETE /api/v1/projects/{project_id}/environments/{environment_id}`
- 后端新增环境变量接口：
  - `GET /api/v1/projects/{project_id}/environments/{environment_id}/variables`
  - `POST /api/v1/projects/{project_id}/environments/{environment_id}/variables`
  - `GET /api/v1/projects/{project_id}/environments/{environment_id}/variables/{variable_id}`
  - `PUT /api/v1/projects/{project_id}/environments/{environment_id}/variables/{variable_id}`
  - `DELETE /api/v1/projects/{project_id}/environments/{environment_id}/variables/{variable_id}`
- 支持能力：
  - 环境新增、编辑、详情、列表、状态更新、软删除
  - 环境变量新增、编辑、详情、列表、软删除
  - 项目内环境编码唯一性校验
  - 环境内变量 Key 唯一性校验
  - 删除环境或变量后可复用原编码/Key
  - 敏感变量 API 返回统一脱敏为 `******`
- 新增后端模块：
  - `app/models/environment.py`
  - `app/schemas/environment.py`
  - `app/services/environment.py`
  - `app/api/v1/endpoints/environments.py`
- 新增测试：
  - 环境 CRUD 流程
  - 环境编码唯一性与删除后复用
  - 环境变量 CRUD 流程
  - 敏感变量脱敏返回
  - 环境变量 Key 唯一性与删除后复用
  - 未登录访问环境接口返回 `401`
- `ruff check .` 通过
- `pytest` 通过，当前 26 个测试
- `alembic upgrade head --sql` 可生成 PostgreSQL 建表 SQL 到 `0002`
- Day 9 仅完成环境管理后端；前端环境管理页按计划放在 Day 10
- 当前本机未安装 Docker/PostgreSQL，真实 PostgreSQL 落库调用待数据库可用后验证；本地已通过 SQLite 内存库覆盖 CRUD 数据行为

## Day 11 验证结果

- 后端新增用例库数据模型：
  - `test_case`
  - `test_case_step`
  - `test_case_variable`
- 新增 Alembic 迁移：
  - `backend/alembic/versions/20260618_1100_0003_test_case_tables.py`
- 后端新增用例管理接口：
  - `GET /api/v1/projects/{project_id}/cases`
  - `POST /api/v1/projects/{project_id}/cases`
  - `GET /api/v1/projects/{project_id}/cases/{case_id}`
  - `PUT /api/v1/projects/{project_id}/cases/{case_id}`
  - `PATCH /api/v1/projects/{project_id}/cases/{case_id}/status`
  - `DELETE /api/v1/projects/{project_id}/cases/{case_id}`
- 后端新增用例步骤接口：
  - `GET /api/v1/projects/{project_id}/cases/{case_id}/steps`
  - `POST /api/v1/projects/{project_id}/cases/{case_id}/steps`
  - `GET /api/v1/projects/{project_id}/cases/{case_id}/steps/{step_id}`
  - `PUT /api/v1/projects/{project_id}/cases/{case_id}/steps/{step_id}`
  - `DELETE /api/v1/projects/{project_id}/cases/{case_id}/steps/{step_id}`
- 后端新增用例变量接口：
  - `GET /api/v1/projects/{project_id}/cases/{case_id}/variables`
  - `POST /api/v1/projects/{project_id}/cases/{case_id}/variables`
  - `GET /api/v1/projects/{project_id}/cases/{case_id}/variables/{variable_id}`
  - `PUT /api/v1/projects/{project_id}/cases/{case_id}/variables/{variable_id}`
  - `DELETE /api/v1/projects/{project_id}/cases/{case_id}/variables/{variable_id}`
- 支持能力：
  - 用例新增、编辑、详情、列表、状态更新、软删除
  - 用例列表按关键字、模块、类型、优先级、状态筛选
  - API 类型用例创建
  - 多步骤 API 用例维护
  - 步骤 `config` 和 `assertion` JSON 配置
  - 用例变量新增、编辑、列表、软删除
  - 用例内变量 Key 唯一性校验
- 新增后端模块：
  - `app/models/test_case.py`
  - `app/schemas/test_case.py`
  - `app/services/test_case.py`
  - `app/api/v1/endpoints/test_cases.py`
- 新增测试：
  - API 用例 CRUD 流程
  - 用例列表筛选和分页
  - 模块必须属于当前项目
  - 多个 API 步骤新增、编辑、删除
  - 用例变量唯一性与删除后复用
  - 未登录访问用例接口返回 `401`
- `ruff check .` 通过
- `pytest` 通过，当前 32 个测试
- `alembic upgrade head --sql` 可生成 PostgreSQL 建表 SQL 到 `0003`
- OpenAPI 已包含用例、步骤、变量接口
- Day 11 仅完成用例库后端；前端用例库列表按计划放在 Day 12

## Day 12 验证结果

- 前端用例库列表页接入真实用例接口：
  - `GET /api/v1/projects/{project_id}/cases`
  - `POST /api/v1/projects/{project_id}/cases`
  - `GET /api/v1/projects/{project_id}/cases/{case_id}`
  - `PUT /api/v1/projects/{project_id}/cases/{case_id}`
  - `PATCH /api/v1/projects/{project_id}/cases/{case_id}/status`
  - `DELETE /api/v1/projects/{project_id}/cases/{case_id}`
- 新增前端类型和接口：
  - `CaseType`
  - `CasePriority`
  - `CaseStatus`
  - `TestCase`
  - `TestCasePayload`
  - `TestCaseListParams`
  - 用例列表、新增、详情、编辑、状态更新、删除 API 方法
- 重写 `src/views/case/CaseView.vue`
- 完成功能：
  - 项目选择
  - 模块筛选
  - 关键字搜索
  - 类型、优先级、状态筛选
  - 用例列表表格
  - 新增用例弹窗
  - 编辑用例弹窗
  - 查看用例详情抽屉
  - 状态快捷更新
  - 删除确认
  - 分页
  - 标签维护
- `npm run lint` 通过
- `npm run build` 通过
- `ruff check .` 通过
- `pytest` 通过，当前 32 个测试
- API 联调验证用例新增、筛选、编辑、删除通过
- 浏览器 Playwright CLI 在当前本机 Chrome headless 启动时崩溃，未生成 Day 12 浏览器截图；页面已通过 TypeScript 构建和 API 联调覆盖主要风险

## Day 13 验证结果

- 前端新增用例详情页：
  - 路由 `/cases/:projectId/:caseId`
  - 用例概要信息
  - 步骤列表
  - API 步骤新增、编辑、删除弹窗
  - 请求配置 JSON 编辑
  - 断言 JSON 编辑
  - JSON 格式错误提示
- 前端用例列表页调整：
  - `查看` 操作从详情抽屉改为进入用例详情页
- 新增前端类型和接口：
  - `StepType`
  - `TestCaseStep`
  - `TestCaseStepPayload`
  - `listTestCaseStepsApi`
  - `createTestCaseStepApi`
  - `updateTestCaseStepApi`
  - `deleteTestCaseStepApi`
- 支持能力：
  - 一个用例维护多个 API 步骤
  - API 步骤维护请求方法和 URL
  - API 步骤维护 `config` JSON
  - API 步骤维护 `assertion` JSON
  - 保存前校验 JSON 必须为对象
- `npm run lint` 通过
- `npm run build` 通过
- `ruff check .` 通过
- `pytest` 通过，当前 32 个测试
- API 联调验证步骤新增、列表、编辑、删除通过
- 当前未接入 Monaco Editor，Day 13 先使用 textarea JSON 编辑器完成 JSON 校验和配置能力

## Day 14 验证结果

- 后端新增测试套件数据模型：
  - `test_suite`
  - `test_suite_case`
- 新增 Alembic 迁移：
  - `backend/alembic/versions/20260618_1400_0004_test_suite_tables.py`
- 后端新增测试套件接口：
  - `GET /api/v1/projects/{project_id}/suites`
  - `POST /api/v1/projects/{project_id}/suites`
  - `GET /api/v1/projects/{project_id}/suites/{suite_id}`
  - `PUT /api/v1/projects/{project_id}/suites/{suite_id}`
  - `PATCH /api/v1/projects/{project_id}/suites/{suite_id}/status`
  - `DELETE /api/v1/projects/{project_id}/suites/{suite_id}`
- 后端新增套件用例接口：
  - `GET /api/v1/projects/{project_id}/suites/{suite_id}/cases`
  - `POST /api/v1/projects/{project_id}/suites/{suite_id}/cases`
  - `GET /api/v1/projects/{project_id}/suites/{suite_id}/cases/{suite_case_id}`
  - `PUT /api/v1/projects/{project_id}/suites/{suite_id}/cases/{suite_case_id}`
  - `DELETE /api/v1/projects/{project_id}/suites/{suite_id}/cases/{suite_case_id}`
- 支持能力：
  - 测试套件新增、编辑、详情、列表、状态更新、软删除
  - 套件列表按关键字、类型、优先级、状态筛选
  - 套件添加、移除用例
  - 套件内用例执行顺序调整
  - 套件内用例启用/禁用
  - 套件用例返回关联用例详情，便于 Day 15 前端展示已选用例
  - 同一套件内活跃用例唯一性校验，删除后可重新添加
  - 拒绝绑定其他项目的用例
- 新增后端模块：
  - `app/models/test_suite.py`
  - `app/schemas/test_suite.py`
  - `app/services/test_suite.py`
  - `app/api/v1/endpoints/test_suites.py`
- 新增测试：
  - 测试套件 CRUD 流程
  - 测试套件列表筛选和分页
  - 套件用例绑定、排序更新、启用禁用、移除和重新添加
  - 套件内重复绑定用例返回 `409`
  - 跨项目用例绑定返回 `404`
  - 未登录访问套件接口返回 `401`
- `ruff check .` 通过
- `pytest` 通过，当前 38 个测试
- `alembic upgrade head --sql` 可生成 PostgreSQL 建表 SQL 到 `0004`
- Day 14 仅完成测试套件后端；前端测试套件页面按计划放在 Day 15

## Day 15 验证结果

- 前端测试套件页接入真实套件接口：
  - `GET /api/v1/projects/{project_id}/suites`
  - `POST /api/v1/projects/{project_id}/suites`
  - `PUT /api/v1/projects/{project_id}/suites/{suite_id}`
  - `PATCH /api/v1/projects/{project_id}/suites/{suite_id}/status`
  - `DELETE /api/v1/projects/{project_id}/suites/{suite_id}`
- 前端套件用例编排接入真实接口：
  - `GET /api/v1/projects/{project_id}/suites/{suite_id}/cases`
  - `POST /api/v1/projects/{project_id}/suites/{suite_id}/cases`
  - `PUT /api/v1/projects/{project_id}/suites/{suite_id}/cases/{suite_case_id}`
  - `DELETE /api/v1/projects/{project_id}/suites/{suite_id}/cases/{suite_case_id}`
- 新增前端类型和接口：
  - `SuiteType`
  - `SuitePriority`
  - `SuiteStatus`
  - `TestSuite`
  - `TestSuitePayload`
  - `TestSuiteListParams`
  - `TestSuiteCase`
  - `TestSuiteCasePayload`
  - 套件列表、新增、编辑、状态更新、删除 API 方法
  - 套件用例列表、添加、更新、移除 API 方法
- 重写 `src/views/suite/SuiteView.vue`
- 完成功能：
  - 项目选择
  - 套件关键字、类型、优先级、状态筛选
  - 套件列表表格
  - 新增/编辑/删除套件
  - 套件状态快捷更新
  - 套件详情摘要
  - 添加用例弹窗
  - 已选用例排序
  - 已选用例启用/禁用
  - 从套件移除用例
  - 分页
- `npm run lint` 通过
- `npm run build` 通过
- `ruff check .` 通过
- `pytest` 通过，当前 38 个测试
- API 联调验证套件列表、套件用例列表、候选用例列表通过
- 本地开发服务已验证：
  - 后端 `http://127.0.0.1:8000`
  - 前端 `http://127.0.0.1:5173/`
- 当前本机未安装 Docker/PostgreSQL，Day 15 页面联调使用临时 SQLite 文件库 `/tmp/automation_day15.db`；生产配置仍使用 `DATABASE_URL`

## Day 16 验证结果

- 后端新增 Mock 管理数据模型：
  - `mock_endpoint`
  - `mock_rule`
- 新增 Alembic 迁移：
  - `backend/alembic/versions/20260618_1600_0005_mock_tables.py`
- 后端新增 Mock 接口管理接口：
  - `GET /api/v1/projects/{project_id}/mocks`
  - `POST /api/v1/projects/{project_id}/mocks`
  - `GET /api/v1/projects/{project_id}/mocks/{endpoint_id}`
  - `PUT /api/v1/projects/{project_id}/mocks/{endpoint_id}`
  - `PATCH /api/v1/projects/{project_id}/mocks/{endpoint_id}/status`
  - `DELETE /api/v1/projects/{project_id}/mocks/{endpoint_id}`
- 后端新增 Mock 规则管理接口：
  - `GET /api/v1/projects/{project_id}/mocks/{endpoint_id}/rules`
  - `POST /api/v1/projects/{project_id}/mocks/{endpoint_id}/rules`
  - `GET /api/v1/projects/{project_id}/mocks/{endpoint_id}/rules/{rule_id}`
  - `PUT /api/v1/projects/{project_id}/mocks/{endpoint_id}/rules/{rule_id}`
  - `DELETE /api/v1/projects/{project_id}/mocks/{endpoint_id}/rules/{rule_id}`
- 后端支持能力：
  - Mock 接口新增、编辑、详情、列表、状态更新、软删除
  - Mock 接口按关键字、环境、方法、状态筛选
  - 同项目同环境下 `method + path` 活跃唯一
  - Mock 规则新增、编辑、详情、列表、软删除
  - Mock 规则按优先级排序
  - 支持 `exact / contains / regex / json_path` 匹配类型
  - 支持响应状态码、响应头、响应体、延迟和启用状态
  - 删除 Mock 接口或规则后可复用路径或规则名
- 前端 Mock 管理页接入真实接口：
  - 项目选择
  - 环境筛选
  - Mock 名称/路径搜索
  - 方法、状态筛选
  - Mock 接口新增、编辑、删除、状态更新
  - Mock 规则新增、编辑、删除
  - Mock 规则详情表格
  - Monaco JSON 编辑器维护匹配配置、响应头、响应体
  - 保存前校验 JSON 格式，匹配配置和响应头必须是 JSON 对象
- 新增前端依赖：
  - `monaco-editor`
- 新增前端类型和接口：
  - `MockMethod`
  - `MockEndpointStatus`
  - `MockRuleMatchType`
  - `MockEndpoint`
  - `MockEndpointPayload`
  - `MockEndpointListParams`
  - `MockRule`
  - `MockRulePayload`
  - Mock 接口列表、新增、编辑、状态更新、删除 API 方法
  - Mock 规则列表、新增、编辑、删除 API 方法
- 重写 `src/views/mock/MockView.vue`
- `ruff check .` 通过
- `pytest` 通过，当前 43 个测试
- `npm run lint` 通过
- `npm run build` 通过
- `alembic upgrade head --sql` 可生成 PostgreSQL 建表 SQL 到 `0005`
- API 联调验证 Mock 列表、规则列表、规则新增和删除通过
- 本地开发服务已验证：
  - 后端 `http://127.0.0.1:8000`
  - 前端 `http://127.0.0.1:5173/`
- 当前本机未安装 Docker/PostgreSQL，Day 16 页面联调使用临时 SQLite 文件库 `/tmp/automation_day16.db`；生产配置仍使用 `DATABASE_URL`
- `monaco-editor` 使 Mock 页面构建产物明显变大，当前不阻塞 MVP；后续可按需做编辑器懒加载或 worker 精简

## Day 17 验证结果

- 后端新增执行中心数据模型：
  - `test_run`
  - `test_run_case`
  - `test_run_log`
- 新增 Alembic 迁移：
  - `backend/alembic/versions/20260618_1700_0006_test_run_tables.py`
- 后端新增执行任务接口：
  - `GET /api/v1/projects/{project_id}/runs`
  - `POST /api/v1/projects/{project_id}/runs`
  - `GET /api/v1/projects/{project_id}/runs/{run_id}`
  - `GET /api/v1/projects/{project_id}/runs/{run_id}/cases`
  - `GET /api/v1/projects/{project_id}/runs/{run_id}/logs`
  - `POST /api/v1/projects/{project_id}/runs/{run_id}/logs`
- 支持能力：
  - 创建执行任务并生成 `RUN-YYYYMMDD-0001` 格式执行编号
  - 校验套件和环境必须属于当前项目
  - 拒绝禁用环境和无启用用例的套件创建执行任务
  - 创建执行任务时自动快照套件内启用用例到 `test_run_case`
  - 创建执行任务时自动写入初始执行日志
  - 执行任务列表支持套件、环境、状态、触发类型和关键字筛选
  - 执行日志支持按等级筛选、按 `after_id` 增量查询和限制条数
- 新增后端模块：
  - `app/models/test_run.py`
  - `app/schemas/test_run.py`
  - `app/services/test_run.py`
  - `app/api/v1/endpoints/test_runs.py`
- 新增测试：
  - 创建执行任务并生成待执行用例和初始日志
  - 执行任务列表筛选和关键字搜索
  - 执行日志新增、等级筛选和增量查询
  - 空套件、跨项目环境、禁用环境的错误路径
  - 未登录访问执行任务接口返回 `401`
- `ruff check .` 通过
- `pytest` 通过，当前 50 个测试
- `alembic upgrade head --sql` 可生成 PostgreSQL 建表 SQL 到 `0006`
- Day 17 仅完成执行中心后端基础落库能力；Celery Worker 和真实执行引擎按计划放在 Day 18+

## Day 18 验证结果

- 后端接入 Celery Worker：
  - `app/workers/celery_app.py`
  - `app/workers/run_tasks.py`
- 新增配置：
  - `CELERY_BROKER_URL`
  - `CELERY_RESULT_BACKEND`
  - 默认未配置时复用 `REDIS_URL`
- 执行任务创建后会尝试投递 Celery 任务：
  - Celery 任务名：`test_runs.execute`
  - Worker 入口：`celery -A app.workers.celery_app worker -l info`
  - 本地 Redis 不可用时接口不回滚已创建的 `test_run`
- Worker 支持能力：
  - 消费执行任务 ID
  - 将 `test_run` 从 `pending` 更新为 `running`
  - 将 `test_run_case` 从 `pending` 更新为 `running`
  - 当前 Day 18 占位执行会把用例标记为 `passed`
  - 成功完成后更新 `test_run` 为 `passed`
  - 执行异常时更新 `test_run` 为 `failed` 并写入错误日志
  - 写入执行开始、完成、失败日志
- 新增测试：
  - Worker 执行 pending 任务后状态变为 `passed`
  - Worker session factory 可被测试注入
  - 执行失败时写入错误日志并更新任务状态
  - Celery 投递成功返回任务 ID
  - Broker 不可用时投递返回 `None`
- `ruff check .` 通过
- `pytest` 通过，当前 55 个测试
- `alembic upgrade head --sql` 可生成 PostgreSQL 建表 SQL 到 `0006`
- `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞当前后端任务
- Day 18 只完成异步任务框架和状态推进；真实 API 用例执行、变量替换、断言和请求/响应快照按计划放在 Day 19

## Day 19 验证结果

- 后端新增执行步骤结果模型：
  - `test_run_step`
- 新增 Alembic 迁移：
  - `backend/alembic/versions/20260618_1900_0007_test_run_step_table.py`
- 后端新增执行步骤查询接口：
  - `GET /api/v1/projects/{project_id}/runs/{run_id}/cases/{run_case_id}/steps`
- 后端新增 API 执行引擎：
  - `app/test_engine/api_runner.py`
- 支持能力：
  - 环境 `base_url` 与步骤 `config.url` 拼接
  - 环境变量和用例变量通过 `{{变量名}}` 递归替换到 headers、query、body 等配置
  - 使用 `httpx.AsyncClient` 执行 API 请求
  - 支持 `GET / POST / PUT / PATCH / DELETE` 等 HTTP 方法
  - 支持状态码断言：`assertion.status_code`
  - 支持简化 JSONPath 断言：`assertion.jsonpath`，例如 `$.code`、`$.data.items[0].name`
  - 支持变量提取：`assertion.extract`
  - 保存每一步的请求快照、响应快照、错误信息和耗时到 `test_run_step`
  - 按步骤结果汇总 `test_run_case` 和 `test_run` 的通过、失败、跳过计数
- Worker 行为调整：
  - Day 18 的占位通过逻辑替换为真实 API 用例执行
  - 无步骤用例会标记为 skipped
  - 断言失败会标记当前用例 failed，并写入错误日志
- 新增测试：
  - 变量递归替换
  - JSONPath 嵌套字段与数组下标解析
  - API 用例真实执行成功并写入步骤快照
  - 断言失败时执行任务落为 failed 并保存错误信息
  - Worker 与执行服务在真实引擎下的状态流转
- `ruff check .` 通过
- `pytest` 通过，当前 59 个测试
- `alembic upgrade head --sql` 可生成 PostgreSQL 建表 SQL 到 `0007`
- `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞当前任务
- Day 19 暂不实现高级 JSONPath 语法、复杂断言表达式、重试策略和 UI 自动化执行；这些可在后续执行中心稳定性阶段扩展

## 版本要求

- 生产推荐 Python `3.12+`
- 当前本地验证使用 Python `3.9.6`
- Node.js `24.14.1`
- npm `11.11.0`
