
from uuid import UUID

from app.domains.rendering.schemas import RenderJobSchema
from app.domains.rendering.repositories.base import RenderRepository


class InMemoryRenderRepository:
    def __init__(self) -> None:
        self._render_jobs: dict[UUID, RenderJobSchema] = {}

    def create(
        self,
        render_job: RenderJobSchema,
    ) -> RenderJobSchema:
        if render_job.id in self._render_jobs:
            raise ValueError("Render job already exists")

        stored = render_job.model_copy(deep=True)
        self._render_jobs[stored.id] = stored

        return stored.model_copy(deep=True)

    def get(
        self,
        render_job_id: UUID,
    ) -> RenderJobSchema | None:
        render_job = self._render_jobs.get(render_job_id)

        if render_job is None:
            return None

        return render_job.model_copy(deep=True)

    def update(
        self,
        render_job: RenderJobSchema,
    ) -> RenderJobSchema:
        if render_job.id not in self._render_jobs:
            raise ValueError("Render job not found")

        stored = render_job.model_copy(deep=True)
        self._render_jobs[stored.id] = stored

        return stored.model_copy(deep=True)

    def delete(
        self,
        render_job_id: UUID,
    ) -> None:
        self._render_jobs.pop(render_job_id, None)

    def list_by_project(
        self,
        project_id: UUID,
    ) -> list[RenderJobSchema]:
        return [
            job.model_copy(deep=True)
            for job in self._render_jobs.values()
            if job.project_id == project_id
        ]
