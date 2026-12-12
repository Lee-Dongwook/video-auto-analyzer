from uuid import uuid4

from app.domains.jobs.dependencies import get_job_service
from app.domains.jobs.schemas import JobStatus, JobType
from app.domains.timeline.schemas import TimelineSchema
from app.domains.video.analysis.tasks import analyze_video_task
from app.domains.video.rendering.schemas import RenderRequest
from app.domains.video.rendering.tasks import render_video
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

def dispatch_analysis_job(video_id: str) -> str:
    job_service = get_job_service()

    job_id = str(uuid4())
    task_id = str(uuid4())

    job_service.create_job_with_id(
        job_id=job_id,
        task_id=task_id,
        job_type=JobType.ANALYSIS,
    )

    try:
        analyze_video_task.apply_async(
            kwargs={
                "job_id": job_id,
                "video_id": video_id,
            },
            task_id=task_id,
            queue="analysis",
        )
    except Exception:
        from app.domains.jobs.schemas import JobStatus

        job_service.update_status(
            job_id,
            JobStatus.FAILED,
            error="Failed to dispatch analysis task.",
        )
        raise

    return job_id

def dispatch_rendering_job(
    timeline: TimelineSchema,
    request: RenderRequest,
) -> str:
    job_service = get_job_service()

    job_id = str(uuid4())
    task_id = str(uuid4())

    job_service.create_job_with_id(
        job_id=job_id,
        task_id=task_id,
        job_type=JobType.RENDERING,
    )

    try:
        render_video.apply_async(
            kwargs={
                "job_id": job_id,
                "timeline_data": timeline.model_dump(mode="json"),
                "request_data": request.model_dump(mode="json"),
            },
            task_id=task_id,
            queue="rendering",
        )
    except Exception:
        job_service.update_status(
            job_id,
            JobStatus.FAILED,
            error="Failed to dispatch rendering task.",
        )
        raise
    
    return job_id
