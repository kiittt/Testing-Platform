# MVP 发布说明

版本：`v0.1.0-mvp`

## 发布范围

本版本交付自动化测试平台 MVP，覆盖从测试资产维护到执行报告查看的主链路：

- 登录与基础鉴权
- 项目、模块、成员管理
- 环境与环境变量管理
- API 用例、步骤、变量管理
- 测试套件与套件用例编排
- Mock 接口与规则管理
- 手动触发套件执行
- Celery Worker 异步执行任务
- API 步骤执行、变量替换、断言、变量提取
- 执行日志、执行取消、执行重试
- 测试报告列表、详情、CSV 导出、步骤快照查看
- Docker Compose 部署文件与部署文档

## 默认账号

- 用户名：`admin`
- 密码：`admin123`

生产环境应修改 `SECRET_KEY`，并按需替换默认管理员策略。

## 验证摘要

- 前端 lint 通过
- 前端生产构建通过
- 后端 Ruff 通过
- 后端测试 `66 passed`
- MVP 主链路测试通过
- 部署文件已交付

## 已知限制

- 本机未安装 Docker，容器构建、Compose 启动和真实 PostgreSQL 容器迁移待 Docker 环境验证。
- 当前登录仍使用本地开发默认账号，尚未完整接入用户表登录和细粒度 RBAC。
- 工作台与系统设置页面仍有静态展示内容。
- 执行引擎 MVP 重点支持 API 用例，UI 自动化、复杂断言表达式、高级 JSONPath、重试策略尚未实现。
- 日志实时展示当前使用轮询，尚未升级 WebSocket。
- Mock 管理完成配置 CRUD，尚未提供独立 Mock Server 请求匹配入口。
- Monaco Editor 相关构建 chunk 偏大，不影响当前构建产物。
- 当前环境 Chrome headless 在 Playwright CLI 启动时存在 `SIGBUS`，部分浏览器截图验收无法在本机补跑。

## 发布前操作

```bash
npm run lint
npm run build
cd ../backend
./.venv/bin/ruff check .
./.venv/bin/pytest -q
```

Docker 环境验证：

```bash
docker compose config
docker compose up -d --build
curl http://localhost:8000/api/v1/health
curl http://localhost:8080
```

## 标签

建议在 Day 30 交付物提交后执行：

```bash
git tag -a v0.1.0-mvp -m "Release v0.1.0 MVP"
```
