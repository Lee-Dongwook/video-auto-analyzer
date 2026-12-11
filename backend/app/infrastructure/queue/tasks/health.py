from celery import Task

from app.domains.jobs.dependencies import get_job_service
from app.domains.jobs.schemas import JobStatus
from app.infrastructure.queue.celery_app import celery_app

class JobTask(Task):
    abstract = True

    def on_success(self, retval, task_id, args, kwargs):
        job_id = kwargs.get("job_id")

        if job_id:
            get_job_service().update_status(
                job_id,
                JobStatus.SUCCEEDED,
                result=retval,
            )

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        job_id = kwargs.get("job_id")

        if job_id:
            get_job_service().update_status(
                job_id,
                JobStatus.FAILED,
                error=str(exc),
            )

@celery_app.task(bind=True, base=JobTask, name="app.infrastructure.queue.tasks.health.ping")
def ping(self, job_id: str) -> dict[str, str]:
    get_job_service().update_status(
        job_id,
        JobStatus.RUNNING,
    )
    
    return {
        "status": "ok",
        "message": "Celery worker is running.",
    }
