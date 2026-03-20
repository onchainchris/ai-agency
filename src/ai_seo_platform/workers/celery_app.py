from celery import Celery

from ai_seo_platform.core.settings import get_settings
from ai_seo_platform.workers import tasks as worker_tasks  # noqa: F401

settings = get_settings()

celery_app = Celery(
    "ai_seo_platform",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_default_queue="general",
    task_track_started=True,
    task_time_limit=60 * 30,
    task_soft_time_limit=60 * 25,
    worker_prefetch_multiplier=1,
)


@celery_app.task(name="system.ping")
def ping() -> str:
    return "pong"
