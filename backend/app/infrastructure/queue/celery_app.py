from celery import Celery
from kombu import Queue

from app.core.config import settings

celery_app = Celery(
    "ai_video_platform",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    # Serialization
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],

    # Timezone
    timezone="UTC",
    enable_utc=True,

    # Queue Configuration
    task_default_queue="default",
    task_queues=(
        Queue("default"),
        Queue("analysis"),
        Queue("rendering"),
        Queue("publishing"),
    ),

    # Task routing
    task_routes={
        "app.domains.video.analysis.tasks.*": {
            "queue": "analysis",
        },
        "app.domains.video.rendering.tasks.*": {
            "queue": "rendering",
        },
        "app.domains.video.publishing.tasks.*": {
            "queue": "publishing",
        },
    },

    # Task execution
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

celery_app.autodiscover_tasks(
    ["app.infrastructure.queue"],
    related_name="tasks",
)
