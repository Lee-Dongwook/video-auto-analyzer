from celery.result import AsyncResult
from fastapi import APIRouter

from app.infrastructure.queue.celery_app import celery_app
from app.infrastructure.queue.tasks.health import ping

router = APIRouter(prefix="/queue", tags=["Queue"])


@router.post("/health")
def enqueue_health_check():
    task = ping.delay()

    return {
        "task_id": task.id,
        "status": "queued",
    }


@router.get("/tasks/{task_id}")
def get_task_status(task_id: str):
    task = AsyncResult(task_id, app=celery_app)

    response = {
        "task_id": task_id,
        "status": task.status,
    }

    if task.successful():
        response["result"] = task.result
    elif task.failed():
        response["error"] = str(task.result)

    return response
