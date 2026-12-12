
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.domains.rendering.models import RenderJobModel
from app.domains.rendering.schemas import (
    RenderFormat,
    RenderJobSchema,
    RenderQuality,
    RenderRequest,
    RenderResolution,
    RenderResultSchema,
    RenderStatus,
)
from app.infrastructure.database.session import get_session_factory


class PostgresRenderRepository:
    def __init__(
        self,
        session_factory: sessionmaker | None = None,
    ) -> None:
        self.session_factory = (
            session_factory or get_session_factory()
        )

    @staticmethod
    def _to_schema(model: RenderJobModel) -> RenderJobSchema:
        return RenderJobSchema(
            id=model.id,
            project_id=model.project_id,
            timeline_id=model.timeline_id,
            status=RenderStatus(model.status),
            request=RenderRequest.model_validate(model.request_data),
            result=(
                RenderResultSchema.model_validate(model.result_data)
                if model.result_data
                else None
            ),
            error_message=model.error_message,
            created_at=model.created_at,
            started_at=model.started_at,
            completed_at=model.completed_at,
        )

    @staticmethod
    def _to_model(render_job: RenderJobSchema) -> RenderJobModel:
        return RenderJobModel(
            id=render_job.id,
            project_id=render_job.project_id,
            timeline_id=render_job.timeline_id,
            status=render_job.status.value,
            request_data=render_job.request.model_dump(mode="json"),
            result_data=(
                render_job.result.model_dump(mode="json")
                if render_job.result
                else None
            ),
            error_message=render_job.error_message,
            created_at=render_job.created_at,
            started_at=render_job.started_at,
            completed_at=render_job.completed_at,
        )

    def create(
        self,
        render_job: RenderJobSchema,
    ) -> RenderJobSchema:
        with self.session_factory() as session:
            with session.begin():
                model = self._to_model(render_job)
                session.add(model)
                session.flush()

                return self._to_schema(model)

    def get(
        self,
        render_job_id: UUID,
    ) -> RenderJobSchema | None:
        with self.session_factory() as session:
            model = session.scalar(
                select(RenderJobModel).where(
                    RenderJobModel.id == render_job_id
                )
            )

            return self._to_schema(model) if model else None

    def update(
        self,
        render_job: RenderJobSchema,
    ) -> RenderJobSchema:
        with self.session_factory() as session:
            with session.begin():
                model = session.get(RenderJobModel, render_job.id)

                if model is None:
                    raise ValueError("Render job not found")

                model.project_id = render_job.project_id
                model.timeline_id = render_job.timeline_id
                model.status = render_job.status.value
                model.request_data = render_job.request.model_dump(
                    mode="json"
                )
                model.result_data = (
                    render_job.result.model_dump(mode="json")
                    if render_job.result
                    else None
                )
                model.error_message = render_job.error_message
                model.started_at = render_job.started_at
                model.completed_at = render_job.completed_at

                session.flush()

                return self._to_schema(model)

    def delete(self, render_job_id: UUID) -> None:
        with self.session_factory() as session:
            with session.begin():
                model = session.get(RenderJobModel, render_job_id)

                if model is not None:
                    session.delete(model)

    def list_by_project(
        self,
        project_id: UUID,
    ) -> list[RenderJobSchema]:
        with self.session_factory() as session:
            models = session.scalars(
                select(RenderJobModel)
                .where(RenderJobModel.project_id == project_id)
                .order_by(RenderJobModel.created_at.desc())
            ).all()

            return [
                self._to_schema(model)
                for model in models
            ]
