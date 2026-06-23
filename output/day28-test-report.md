# Day 28 测试报告

## 测试范围

- 后端单元测试与服务测试
- API 主链路联调测试
- 执行引擎、取消、重试和异常路径测试
- 鉴权与安全相关测试
- 前端 lint 与生产构建
- Alembic PostgreSQL 迁移 SQL 生成
- 本地前后端服务冒烟

## 测试结果

| 检查项 | 命令或方式 | 结果 |
|---|---|---|
| 前端静态检查 | `npm run lint` | 通过 |
| 前端生产构建 | `npm run build` | 通过 |
| 后端 Ruff | `./.venv/bin/ruff check .` | 通过 |
| 后端全量测试 | `./.venv/bin/pytest -q` | 66 passed |
| MVP 主链路测试 | `./.venv/bin/python -m pytest tests/test_mvp_flow.py -q` | 1 passed |
| 安全与执行相关测试 | `./.venv/bin/python -m pytest tests/test_security.py tests/test_auth.py tests/test_run_workers.py tests/test_api_runner.py -q` | 17 passed |
| 数据库迁移 SQL | `./.venv/bin/alembic upgrade head --sql` | 可生成到 `0007` |
| 后端健康检查 | `GET /api/v1/health` | 200 |
| 登录接口 | `POST /api/v1/auth/login` | 200 |
| OpenAPI | `GET /api/v1/openapi.json` | 200 |
| 前端路由 fallback | `GET /dashboard` | 200 |

## 修复清单

- Day 28 测试未发现需要立即修复的 P0/P1 阻塞问题。

## 已知非阻塞问题

- `npm run build` 仍有 Monaco Editor 和主包 chunk 偏大的 Vite/Rollup 提示，不影响构建产物生成。后续可通过 Mock 页面编辑器懒加载、Monaco worker 精简、manual chunks 优化。
- 当前环境的 Chrome headless 在 Playwright CLI 启动时 `SIGBUS` 退出，浏览器级页面截图未能在 Day 28 生成；已改用前端构建、服务路由冒烟和既有 Playwright 验收记录覆盖关键风险。
- 本次数据库迁移验证为 PostgreSQL SQL 生成验证，未连接真实 PostgreSQL 执行 `alembic upgrade head`。Day 29 部署日应在 Docker Compose 环境中补真实迁移验证。

## 结论

Day 28 测试通过。当前未发现 P0/P1 问题，MVP 主链路、鉴权、执行引擎、报告查询和迁移脚本处于可继续进入 Day 29 部署与文档阶段的状态。
