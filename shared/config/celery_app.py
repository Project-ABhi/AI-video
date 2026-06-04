from celery import Celery
from shared.config.settings import get_settings

settings = get_settings()

celery_app = Celery(
    "autocontentai",
    broker=settings.rabbitmq_url,
    backend=settings.redis_url,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone=settings.timezone,
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    beat_schedule={
        "fetch-trends-hourly": {
            "task": "tasks.fetch_all_trends",
            "schedule": 3600.0,
        },
        "auto-generate-scripts": {
            "task": "tasks.auto_generate_scripts",
            "schedule": 7200.0,
        },
    },
)
