from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "automation_platform",
    broker=settings.celery_broker,
    backend=settings.celery_backend,
    include=["app.workers.run_tasks"],
)

celery_app.conf.update(
    accept_content=["json"],
    broker_connection_max_retries=0,
    broker_connection_timeout=1,
    broker_transport_options={
        "max_retries": 0,
        "socket_connect_timeout": 1,
        "socket_timeout": 1,
    },
    enable_utc=True,
    result_serializer="json",
    task_serializer="json",
    task_track_started=True,
    timezone="UTC",
)

app = celery_app
