from uuid import uuid4

from app.domains.jobs.dependencies import get_job_service
from app.domains.jobs.schemas import JobType
from app.infrastructure.queue.tasks.demo import simulate_progress

def dispatch_demo_job() -> str:
    job_service = get_job_service()

    job_id = str(uuid4())
    task_id = str(uuid4())

    job_service.create_job_with_id(
        job_id=job_id,
        task_id=task_id,
        job_type=JobType.ANALYSIS,
    )

    try:
        simulate_progress.apply_async(
            kwargs={"job_id": job_id},
            task_id=task_id,
        )
    except Exception:
        job_service.update_status(
            job_id,
            status="failed",
            error="Failed to dispatch Celery task.",
        )
        raise
    
    return job_id
