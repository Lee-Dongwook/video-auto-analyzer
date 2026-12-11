from celery.result import AsyncResult
from fastapi import APIRouter, HTTPException
from uuid import uuid4

from app.domains.jobs.dependencies import get_job_service
from app.domains.jobs.schemas import JobType
from app.infrastructure.queue.celery_app import celery_app
from app.infrastructure.queue.tasks.health import ping
from app.domains.jobs.service import (
    InvalidJobTransitionError,
    JobNotFoundError,
)

router = APIRouter(prefix="/queue", tags=["Queue"])


@router.post("/health")
def enqueue_health_check():
    job_id = str(uuid4())
    task_id = str(uuid4())

    job = get_job_service().create_job_with_id(
        job_id=job_id,
        task_id=task_id,
        job_type=JobType.RENDERING,
    )

    ping.apply_async(
        kwargs={"job_id": job.job_id},
        task_id=task_id,
    )

    return {
        "job_id": job.job_id,
        "task_id": task_id,
        "status": job.status,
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

@router.get("/jobs")
def list_jobs():
    return get_job_service().list_jobs()

@router.get("/jobs/{job_id}")
def get_job(job_id: str):
    try:
        return get_job_service().get_job(job_id)
    except JobNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@router.post("/jobs/{job_id}/cancel")
def cancel_job(job_id: str):
    try:
        return get_job_service().cancel_job(job_id)
    except JobNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc
    except InvalidJobTransitionError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc
