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

## Day 20 验证结果

- 前端执行中心页面接入真实执行任务接口：
  - `GET /api/v1/projects/{project_id}/runs`
  - `POST /api/v1/projects/{project_id}/runs`
  - `GET /api/v1/projects/{project_id}/runs/{run_id}`
  - `GET /api/v1/projects/{project_id}/runs/{run_id}/cases`
  - `GET /api/v1/projects/{project_id}/runs/{run_id}/logs`
  - `GET /api/v1/projects/{project_id}/runs/{run_id}/cases/{run_case_id}/steps`
- 新增前端类型和接口：
  - `RunTriggerType`
  - `RunStatus`
  - `RunCaseStatus`
  - `RunStepStatus`
  - `RunLogLevel`
  - `TestRun`
  - `TestRunCase`
  - `TestRunDetail`
  - `TestRunCreatePayload`
  - `TestRunListParams`
  - `TestRunLog`
  - `TestRunStep`
  - 执行任务列表、创建、详情、用例结果、日志和步骤查询 API 方法
- 重写 `src/views/execution/ExecutionView.vue`
- 完成功能：
  - 项目选择
  - 测试套件选择
  - 运行环境选择
  - 手动触发套件执行
  - 执行任务列表、状态筛选和关键字搜索
  - 执行统计卡片
  - 用例结果列表和失败原因展示
  - 执行日志展示与增量轮询
  - 步骤详情抽屉
  - 请求快照、响应快照和错误信息查看
- `npm run lint` 通过
- `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞当前任务
- `ruff check .` 通过
- `pytest` 通过，当前 59 个测试
- Day 20 完成执行中心前端闭环；后续可继续扩展取消执行、重试、批量运行、报告跳转和更细粒度断言展示

## Day 21 验证结果

- 后端执行日志增量查询增强：
  - `GET /api/v1/projects/{project_id}/runs/{run_id}/logs`
  - 保留 `after_id` 增量参数
  - 新增 `after_created_at` 增量参数
  - 同时间戳内连续写入日志时，前端可结合时间游标和日志 ID 去重，避免漏拉
  - 日志查询继续支持 `level` 和 `limit`
- 前端执行日志体验增强：
  - 日志区从纯文本改为结构化日志流
  - 日志按 `INFO / WARN / ERROR` 等级展示标签和左侧色条
  - 日志 context 以内联 JSON 展示
  - 初次加载和增量轮询追加日志后自动滚动到底部
  - 移动端日志行自动切换为单列布局
- 执行中心轮询逻辑调整：
  - 运行中任务继续轮询任务详情和日志增量接口
  - 新日志按 ID 去重后追加
  - 终态任务自动刷新列表并停止轮询
- 新增后端测试：
  - `after_created_at` 增量查询可保留同时间戳内的新日志
- `npm run lint` 通过
- `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞当前任务
- `ruff check .` 通过
- `pytest` 通过，当前 60 个测试
- Playwright 验证执行中心可从前端触发套件执行，执行期间持续刷新日志，完成后展示通过状态和分级日志

## Day 22 验证结果

- 后端执行稳定性增强：
  - 创建执行任务前检查同项目、同套件、同环境是否已有 `pending / running` 任务
  - 重复创建活跃执行任务时返回 `409` 和业务码 `40011`
  - Celery 投递前增加 Redis `SET NX EX` 短锁，避免同一个 run 被重复投递
  - Redis 锁不可用时不阻断任务创建，仍保留数据库状态兜底
- 后端新增取消执行接口：
  - `PATCH /api/v1/projects/{project_id}/runs/{run_id}/cancel`
  - `pending / running` 任务可取消为 `canceled`
  - 未完成用例会标记为 `skipped`
  - 取消时写入 `test run canceled` warning 日志
  - 已通过或已失败任务不允许取消
- Worker 稳定性增强：
  - 执行前和每个用例执行前检查任务是否已取消
  - 已取消任务不会被后续执行流程覆盖为 passed/failed
  - 执行异常仍落库为 failed 并写入错误日志
- 前端执行中心增强：
  - 执行控制区新增“取消执行”按钮
  - 执行任务表新增行内取消入口
  - 仅 `pending / running` 任务允许取消
  - 取消后刷新任务详情、用例结果和日志
- 新增后端测试：
  - 重复创建活跃执行任务会被拒绝
  - 取消 pending 任务后用例标记为 skipped，并允许再次创建新任务
  - Redis 锁存在时不会重复投递 Celery 任务
- `npm run lint` 通过
- `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞当前任务
- `ruff check .` 通过
- `pytest` 通过，当前 63 个测试
- Playwright 验证执行中心可取消 pending 任务，取消后状态更新为 canceled，并刷新用例结果和 warning 日志

## Day 23 验证结果

- 前端测试报告页接入真实执行数据：
  - 加载项目列表并按项目读取最近执行任务
  - 支持按执行编号搜索报告
  - 支持按执行状态筛选报告
  - 报告页不再使用静态占位数据
- 报告分析能力：
  - 汇总报告数、用例通过率、失败用例数和平均耗时
  - 按最近 7 天执行创建时间展示通过率趋势
  - 展示 `pending / running / passed / failed / canceled` 状态分布
  - 汇总失败和取消执行，形成待复核报告列表
- 报告与执行中心打通：
  - 最近报告列表支持跳转到执行中心
  - 跳转时携带项目、套件、环境、执行编号和任务 ID
  - 执行中心支持从 URL query 初始化选中的执行任务
- 新增报告页响应式样式：
  - 报告筛选栏
  - 汇总指标区
  - 趋势柱图
  - 状态分布条
- `npm run lint` 通过
- `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞当前任务
- `ruff check .` 通过
- `pytest` 通过，当前 63 个测试
- Playwright 验证测试报告页可展示真实执行数据，并可跳转回执行中心定位对应任务

## Day 24 验证结果

- 后端新增执行重试能力：
  - `POST /api/v1/projects/{project_id}/runs/{run_id}/retry`
  - 仅终态任务允许重试，`pending / running` 任务重试会返回 `400` 和业务码 `40013`
  - 重试会复用原执行任务的套件和环境创建新的 pending 执行任务
  - 重试创建的新任务会写入 `test run retried` 日志，并记录来源任务 ID、执行编号和来源状态
  - 重试任务继续走 Celery 投递和 Redis 投递锁
- 前端执行中心增强：
  - 执行控制区新增“重试执行”按钮
  - 执行任务表新增行内“重试”入口
  - 仅 `passed / failed / canceled` 任务允许重试
  - 重试成功后自动选中新执行任务并开始轮询
- 前端测试报告页增强：
  - 最近报告列表新增“重试”入口
  - 失败与取消待复核列表新增“重试”入口
  - 从报告页重试成功后会跳转到执行中心定位新任务
- 新增后端测试：
  - 取消后的执行任务可以重试为新的 pending 任务
  - 重试任务会记录来源执行日志
  - 活跃执行任务不允许重试
- `npm run lint` 通过
- `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞当前任务
- `ruff check .` 通过
- `pytest` 通过，当前 65 个测试
- Playwright 验证报告页可从已取消报告发起重试，并跳转到执行中心定位新建重试任务

## Day 25 验证结果

- 前端测试报告页新增单份报告详情：
  - 最近报告列表新增“报告”入口
  - 报告详情以抽屉展示，不离开当前报告页
  - 详情汇总状态、通过率、通过用例数和耗时
  - 详情内展示用例结果列表、状态、耗时和错误信息
  - 详情内展示执行日志，并保留日志等级与 context
- 前端测试报告页新增导出能力：
  - 报告总览区新增“导出 CSV”
  - 导出当前筛选结果中的报告编号、状态、套件、环境、通过率、失败数、跳过数、耗时和创建时间
  - CSV 增加 UTF-8 BOM，便于表格软件正确识别中文
- 新增报告详情样式：
  - 抽屉摘要指标
  - 日志深色列表
  - 日志等级色条
- `npm run lint` 通过
- `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞当前任务
- `ruff check .` 通过
- `pytest` 通过，当前 65 个测试
- Playwright 验证报告详情抽屉可展示用例结果和执行日志，CSV 导出按钮可触发下载

## Day 26 验证结果

- 前端测试报告页继续完善报告定位能力：
  - 报告详情的用例结果列表新增“步骤”入口
  - 可在报告页内打开单个用例的步骤详情，不需要跳转执行中心
  - 步骤详情展示步骤名称、状态和耗时
  - 步骤详情支持查看请求快照、响应快照和错误信息
  - 无步骤快照时展示空状态
- 复用执行中心已有执行步骤接口：
  - `GET /api/v1/projects/{project_id}/runs/{run_id}/cases/{run_case_id}/steps`
- 新增报告步骤详情样式：
  - 抽屉内表格和快照区域保持稳定间距
  - 快照区域复用统一的等宽 JSON 面板
- `npm run lint` 通过
- `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞当前任务
- `ruff check .` 通过
- `pytest` 通过，当前 65 个测试
- Playwright 验证报告详情可打开用例步骤抽屉，并展示请求快照、响应快照和错误信息

## Day 27 验证结果

- 新增后端 MVP 主链路联调测试 `tests/test_mvp_flow.py`：
  - 使用真实登录接口获取 Bearer Token
  - 创建项目、模块、环境、环境变量
  - 创建 API 用例、用例变量和两步 API 步骤
  - 创建测试套件并绑定用例
  - 创建执行任务并通过执行引擎完成执行
  - 通过报告列表、报告详情、用例结果、执行日志和步骤快照接口复核结果
- 联调覆盖的数据契约：
  - 统一响应结构保持 `code/message/data`
  - 执行列表支持关键字和状态筛选
  - 报告详情返回通过状态和用例结果
  - 日志顺序包含创建、开始、用例开始、用例通过和执行完成
  - 步骤快照包含变量替换后的请求 URL、Header 和响应 Body
- 使用 `httpx.MockTransport` 模拟被测 API，避免外部网络影响联调稳定性
- `tests/test_mvp_flow.py` 单测通过
- `npm run lint` 通过
- `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞当前任务
- `ruff check .` 通过
- `pytest` 通过，当前 66 个测试

## Day 28 验证结果

- 完成系统测试与缺陷复核，测试报告见：
  - `output/day28-test-report.md`
- 后端验证：
  - `ruff check .` 通过
  - `pytest -q` 通过，当前 66 个测试
  - `tests/test_mvp_flow.py` 主链路联调测试通过
  - 鉴权、安全、执行 Worker、API Runner 相关测试通过
- 前端验证：
  - `npm run lint` 通过
  - `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞 MVP
- 数据库迁移验证：
  - `alembic upgrade head --sql` 可生成 PostgreSQL 建表 SQL 到 `0007`
- 本地服务冒烟：
  - 后端健康检查 `GET /api/v1/health` 返回 `200`
  - 登录接口 `POST /api/v1/auth/login` 返回 `200`
  - OpenAPI `GET /api/v1/openapi.json` 返回 `200`
  - 前端路由 `/dashboard` 返回 `200`
- 修复清单：
  - Day 28 未发现需要立即修复的 P0/P1 阻塞问题
- 已知非阻塞问题：
  - 当前本机 Chrome headless 在 Playwright CLI 启动时 `SIGBUS` 退出，浏览器截图验收未能在 Day 28 生成；已通过前端构建、服务冒烟和既有 Playwright 验收记录覆盖主要风险
  - 本次迁移仅验证 SQL 生成，真实 PostgreSQL `alembic upgrade head` 待 Day 29 Docker Compose 部署环境验证

## Day 29 验证结果

- 新增部署文件：
  - `backend/Dockerfile`
  - `backend/docker-entrypoint.sh`
  - `frontend/Dockerfile`
  - `frontend/nginx.conf`
  - `DEPLOYMENT.md`
- 完善 `docker-compose.yml`：
  - 新增 `backend` FastAPI 服务
  - 新增 `worker` Celery Worker 服务
  - 新增 `frontend` Nginx 静态资源服务
  - 保留并串联 `postgres` 与 `redis`
  - 后端启动前默认执行 `alembic upgrade head`
  - Worker 依赖后端健康检查后启动，避免重复执行迁移
- 完善部署环境变量：
  - Compose 内默认使用 `postgres` 和 `redis` 服务名作为连接主机
  - 前端生产默认使用同源 `/api/v1`
  - CORS 增加 `8080` 前端访问地址
- 新增部署文档 `DEPLOYMENT.md`：
  - 启动说明
  - 环境变量说明
  - 数据库迁移说明
  - Worker 说明
  - 常用运维命令
- Day 29 部署验证报告见：
  - `output/day29-deployment-report.md`
- 验证结果：
  - `docker-compose.yml` YAML 语法校验通过
  - `npm run lint` 通过
  - `npm run build` 通过；仍存在 Monaco/Rollup 大 chunk 提示，不阻塞部署
  - `ruff check .` 通过
  - `pytest -q` 通过，当前 66 个测试
- 当前限制：
  - 本机未安装 Docker，`docker compose config/build/up` 和真实 PostgreSQL 容器迁移待 Docker 环境验证

## Day 30 验收结果

- 新增发布交付物：
  - `RELEASE_NOTES.md`
  - `output/day30-acceptance-checklist.md`
  - `output/day30-demo-script.md`
  - `output/day30-demo-data.json`
  - `output/day30-known-issues-and-roadmap.md`
- MVP 验收主链路已覆盖：
  - 登录
  - 创建项目
  - 创建环境
  - 创建用例
  - 创建套件
  - 执行套件
  - 查看日志
  - 查看报告
- 发布建议版本：
  - `v0.1.0-mvp`
- 当前未直接打 Git tag：
  - Day 30 交付物需要先提交
  - 提交后可执行 `git tag -a v0.1.0-mvp -m "Release v0.1.0 MVP"`

## 版本要求

- 生产推荐 Python `3.12+`
- 当前本地验证使用 Python `3.9.6`
- Node.js `24.14.1`
- npm `11.11.0`
