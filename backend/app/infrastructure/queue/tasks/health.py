
from app.infrastructure.queue.celery_app import celery_app


@celery_app.task(name="app.infrastructure.queue.tasks.health.ping")
def ping() -> dict[str, str]:
    return {
        "status": "ok",
        "message": "Celery worker is running.",
    }
