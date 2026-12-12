import time
from typing import Any

from app.domains.jobs.dependencies import get_job_service
from app.infrastructure.queue.celery_app import celery_app
from app.infrastructure.queue.job_task import JobTask


@celery_app.task(
    bind=True,
    base=JobTask,
    name="app.infrastructure.queue.tasks.demo.simulate_progress"
)
def simulate_progress(
    self: JobTask,
    job_id: str,
) -> dict[str, Any]:
    job_service = get_job_service()

    for progress in (10, 30, 60, 90):
        time.sleep(0.5)
    
        job_service.update_progress(job_id, progress)

        self.update_state(
            state="PROGRESS",
            meta={"progress": progress},
        )

    return {
        "message": "Demo task completed.",
        "job_id": job_id,
    }
