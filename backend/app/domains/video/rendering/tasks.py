from typing import Any

from app.domains.jobs.dependencies import get_job_service
from app.domains.jobs.schemas import JobStatus
from app.domains.timeline.schemas import TimelineSchema
from app.domains.timeline.service import TimelineService
from app.domains.video.rendering.schemas import RenderRequest
from app.domains.video.rendering.service import RenderingService
from app.infrastructure.queue.celery_app import celery_app
from app.infrastructure.queue.job_task import JobTask

@celery_app.task(
    bind=True,
    base=JobTask,
    name="app.domains.video.rendering.tasks.render_video"
)
def render_video(
    self,
    job_id: str,
    timeline_data: dict[str, Any],
    request_data: dict[str, Any],
) -> dict[str, Any]:
    job_service = get_job_service()

    timeline = TimelineSchema.model_validate(timeline_data)
    request = RenderRequest.model_validate(request_data)

    if str(timeline.id) != request.timeline_id:
        raise ValueError("Timeline ID does not match render request.")
    
    timeline_service = TimelineService()
    timeline_service.create_timeline(timeline)

    rendering_service = RenderingService(
        timeline_service=timeline_service,
    )

    job_service.update_stage(
        job_id,
        current_stage="preparing",
        message="Preparing video rendering.",
        progress=10,
    )

    result = rendering_service.render(request)

    job_service.update_stage(
        job_id,
        current_stage="finalizing",
        message="Video rendering completed.",
        progress=100,
    )

    return result.model_dump(mode="json")
