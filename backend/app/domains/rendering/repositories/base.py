
from typing import Protocol
from uuid import UUID

from app.domains.rendering.schemas import RenderJobSchema


class RenderRepository(Protocol):
    def create(
        self,
        render_job: RenderJobSchema,
    ) -> RenderJobSchema:
        ...

    def get(
        self,
        render_job_id: UUID,
    ) -> RenderJobSchema | None:
        ...

    def update(
        self,
        render_job: RenderJobSchema,
    ) -> RenderJobSchema:
        ...

    def delete(
        self,
        render_job_id: UUID,
    ) -> None:
        ...

    def list_by_project(
        self,
        project_id: UUID,
    ) -> list[RenderJobSchema]:
        ...
