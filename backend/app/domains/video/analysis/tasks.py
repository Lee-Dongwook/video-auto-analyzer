from typing import Any

from celery import shared_task

from app.infrastructure.queue.celery_app import celery_app
from app.infrastructure.queue.job_task import JobTask
from app.domains.video.service import VideoService

@celery_app.task(
    bind=True,
    base=JobTask,
    name="app.domains.video.analysis.tasks.analyze_video"
)
def analyze_video_task(
    self: JobTask,
    job_id: str,
    video_id: str,
) -> dict[str, Any]:
    video_service = VideoService()

    result = video_service.analyze_video(video_id)

    return {
        "video_id": video_id,
        "analysis": result,
    }
