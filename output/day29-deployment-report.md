# Day 29 部署验证报告

## 交付物

- `backend/Dockerfile`
- `backend/.dockerignore`
- `backend/docker-entrypoint.sh`
- `frontend/Dockerfile`
- `frontend/.dockerignore`
- `frontend/nginx.conf`
- `docker-compose.yml`
- `DEPLOYMENT.md`

## 部署能力

- `postgres`：PostgreSQL 16，持久化数据卷和健康检查
- `redis`：Redis 7，持久化数据卷和健康检查
- `backend`：FastAPI API 服务，依赖 PostgreSQL/Redis 健康检查，启动时默认执行 `alembic upgrade head`
- `worker`：Celery Worker，依赖后端健康检查，复用后端镜像并禁用启动迁移
- `frontend`：Nginx 托管 Vue 构建产物，支持 history 路由 fallback，并将 `/api/` 代理到后端

## 验证结果

| 检查项 | 命令或方式 | 结果 |
|---|---|---|
| Compose YAML 语法 | `ruby -e "require 'yaml'; YAML.load_file('docker-compose.yml')"` | 通过 |
| 前端静态检查 | `npm run lint` | 通过 |
| 前端生产构建 | `npm run build` | 通过 |
| 后端 Ruff | `./.venv/bin/ruff check .` | 通过 |
| 后端全量测试 | `./.venv/bin/pytest -q` | 66 passed |
| 部署文件存在性 | 静态检查 | 通过 |
| Docker Compose 解析 | `docker compose config` | 未执行，本机未安装 Docker |
| 镜像构建 | `docker compose build` | 未执行，本机未安装 Docker |
| Compose 启动 | `docker compose up -d` | 未执行，本机未安装 Docker |
| 真实 PostgreSQL 迁移 | `docker compose run --rm backend alembic upgrade head` | 未执行，本机未安装 Docker |

## 已知限制

- 当前本机没有 Docker 命令，Day 29 已完成部署文件与文档交付，但真实容器构建、Compose 解析、服务启动、PostgreSQL 实库迁移仍需要在安装 Docker 的环境执行。
- Compose 通过变量插值读取 `.env`，未创建 `.env` 时会使用 `docker-compose.yml` 中的默认值；生产环境仍应先执行 `cp .env.example .env` 并修改密钥与数据库密码。
- 前端构建仍有 Monaco Editor 相关大 chunk 提示，不影响镜像构建和静态资源产出。

## 后续验证命令

在安装 Docker 的环境中执行：

```bash
docker compose config
docker compose up -d --build
docker compose ps
curl http://localhost:8000/api/v1/health
curl http://localhost:8080
docker compose logs --tail=100 backend
docker compose logs --tail=100 worker
```
