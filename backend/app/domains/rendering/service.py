
from datetime import datetime, timezone
from uuid import UUID, uuid4

from app.domains.rendering.repositories import (
    InMemoryRenderRepository,
    RenderRepository,
)
from app.domains.rendering.schemas import (
    RenderJobSchema,
    RenderRequest,
    RenderResultSchema,
    RenderStatus,
)
from app.domains.timeline.service import TimelineService


class RenderingService:
    def __init__(
        self,
        repository: RenderRepository | None = None,
        timeline_service: TimelineService | None = None,
    ) -> None:
        self.repository = repository or InMemoryRenderRepository()
        self.timeline_service = timeline_service or TimelineService()

    def create_render_job(
        self,
        request: RenderRequest,
    ) -> RenderJobSchema:
        timeline = self.timeline_service.get_timeline(
            request.timeline_id
        )

        render_job = RenderJobSchema(
            id=uuid4(),
            project_id=timeline.project_id,
            timeline_id=timeline.id,
            status=RenderStatus.PENDING,
            request=request,
            created_at=datetime.now(timezone.utc),
        )

        return self.repository.create(render_job)

    def get_render_job(
        self,
        render_job_id: UUID,
    ) -> RenderJobSchema:
        render_job = self.repository.get(render_job_id)

        if render_job is None:
            raise ValueError("Render job not found")

        return render_job

    def list_render_jobs(
        self,
        project_id: UUID,
    ) -> list[RenderJobSchema]:
        return self.repository.list_by_project(project_id)

    def start_render_job(
        self,
        render_job_id: UUID,
    ) -> RenderJobSchema:
        render_job = self.get_render_job(render_job_id)

        if render_job.status != RenderStatus.PENDING:
            raise ValueError("Render job is not pending")

        updated_job = render_job.model_copy(
            update={
                "status": RenderStatus.PROCESSING,
                "started_at": datetime.now(timezone.utc),
                "error_message": None,
            }
        )

        return self.repository.update(updated_job)

    def complete_render_job(
        self,
        render_job_id: UUID,
        result: RenderResultSchema,
    ) -> RenderJobSchema:
        render_job = self.get_render_job(render_job_id)

        if render_job.status != RenderStatus.PROCESSING:
            raise ValueError("Render job is not processing")

        updated_job = render_job.model_copy(
            update={
                "status": RenderStatus.COMPLETED,
                "result": result,
                "completed_at": datetime.now(timezone.utc),
                "error_message": None,
            }
        )

        return self.repository.update(updated_job)

    def fail_render_job(
        self,
        render_job_id: UUID,
        error_message: str,
    ) -> RenderJobSchema:
        render_job = self.get_render_job(render_job_id)

        if render_job.status != RenderStatus.PROCESSING:
            raise ValueError("Render job is not processing")

        updated_job = render_job.model_copy(
            update={
                "status": RenderStatus.FAILED,
                "error_message": error_message,
                "completed_at": datetime.now(timezone.utc),
            }
        )

        return self.repository.update(updated_job)
