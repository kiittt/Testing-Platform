# 部署说明

本文档对应 Day 29 可部署版本，面向 Docker Compose 单机部署。

## 依赖

- Docker 24+
- Docker Compose v2+

## 服务组成

- `frontend`：Nginx 托管 Vue 静态资源，并反向代理 `/api/` 到后端
- `backend`：FastAPI API 服务，启动时默认执行 `alembic upgrade head`
- `worker`：Celery Worker，消费测试执行任务
- `postgres`：PostgreSQL 16
- `redis`：Redis 7

## 环境变量

复制根目录示例文件：

```bash
cp .env.example .env
```

生产部署前至少修改：

- `SECRET_KEY`：必须替换为随机强密钥
- `POSTGRES_USER` / `POSTGRES_PASSWORD`：数据库账号和密码
- `DATABASE_URL`：数据库连接串，Compose 内默认主机名为 `postgres`
- `REDIS_URL`：Redis 连接串，Compose 内默认主机名为 `redis`
- `CELERY_BROKER_URL`：Celery Broker
- `CELERY_RESULT_BACKEND`：Celery 结果后端
- `BACKEND_CORS_ORIGINS`：允许访问 API 的前端域名

Compose 内推荐值：

```env
DATABASE_URL=postgresql+asyncpg://automation:automation@postgres:5432/automation_platform
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/2
```

## 启动

```bash
docker compose up -d --build
```

访问：

- 前端：http://localhost:8080
- 后端健康检查：http://localhost:8000/api/v1/health
- OpenAPI：http://localhost:8000/api/v1/docs

默认本地管理员账号：

- 用户名：`admin`
- 密码：`admin123`

## 数据库迁移

`backend` 容器启动时默认执行：

```bash
alembic upgrade head
```

如需手动执行：

```bash
docker compose run --rm backend alembic upgrade head
```

生成 SQL 预览：

```bash
docker compose run --rm backend alembic upgrade head --sql
```

如需禁用启动时自动迁移：

```env
RUN_MIGRATIONS=false
```

## Worker

执行中心创建任务后会投递 Celery 任务。Worker 启动命令：

```bash
celery -A app.workers.celery_app worker -l info
```

Compose 已内置 `worker` 服务，通常无需手动执行。

## 常用运维命令

查看服务状态：

```bash
docker compose ps
```

查看日志：

```bash
docker compose logs -f backend
docker compose logs -f worker
docker compose logs -f frontend
```

停止服务：

```bash
docker compose down
```

停止并删除数据卷：

```bash
docker compose down -v
```

## Day 29 验证清单

- `docker compose config` 可解析
- 前端镜像可构建生产静态资源
- 后端镜像包含 API、Alembic 和 Worker 依赖
- Nginx 支持前端 history 路由 fallback
- Nginx 将 `/api/` 反向代理到 `backend:8000`
- 数据库迁移命令已文档化
