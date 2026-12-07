from celery import Celery
from celery.schedules import crontab
from app.config import settings

celery_app = Celery(
    "dataforge",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.workers.tasks", "app.workers.retention_reminders"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    beat_schedule={
        "dataset-inactivity-reminders": {
            "task": "app.workers.retention_reminders.send_due_dataset_reminders",
            "schedule": crontab(hour=9, minute=0),
        },
    },
)
