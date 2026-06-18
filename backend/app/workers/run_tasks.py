import logging
from collections.abc import Callable
from typing import Optional
from uuid import UUID

import anyio
import redis
from celery.result import AsyncResult
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core.config import settings
from app.db.session import AsyncSessionLocal
from app.services.test_run import execute_test_run
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)
RUN_LOCK_TTL_SECONDS = 60 * 60


def acquire_run_lock(
    run_id: UUID,
    *,
    redis_url: str = settings.redis_url,
    ttl_seconds: int = RUN_LOCK_TTL_SECONDS,
) -> bool:
    try:
        client = redis.Redis.from_url(redis_url)
        return bool(client.set(f"test_run:enqueue:{run_id}", "1", nx=True, ex=ttl_seconds))
    except Exception:
        logger.warning("failed to acquire test run enqueue lock", exc_info=True)
        return True


async def execute_test_run_job(
    run_id: UUID,
    *,
    session_factory: async_sessionmaker[AsyncSession] = AsyncSessionLocal,
) -> str:
    async with session_factory() as session:
        run = await execute_test_run(session, run_id)
        return run.status


@celery_app.task(name="test_runs.execute", bind=True)
def execute_test_run_task(_: object, run_id: str) -> str:
    return anyio.run(execute_test_run_job, UUID(run_id))


def enqueue_test_run(
    run_id: UUID,
    *,
    task_sender: Callable[[str], AsyncResult] = execute_test_run_task.delay,
) -> Optional[str]:
    if not acquire_run_lock(run_id):
        logger.info(
            "test run enqueue skipped because lock already exists",
            extra={"run_id": run_id},
        )
        return None

    try:
        result = task_sender(str(run_id))
    except Exception:
        logger.warning("failed to enqueue test run task", exc_info=True)
        return None
    return result.id
