
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.domains.discovery.references.models import ReferenceVideoModel
from app.domains.discovery.references.schemas import (
    ReferenceVideoCreate,
    ReferenceVideoSchema,
)
from app.infrastructure.database.session import get_session_factory


class PostgresReferenceVideoRepository:
    def __init__(self):
        self.session_factory = get_session_factory()

    def create(
        self,
        data: ReferenceVideoCreate,
    ) -> ReferenceVideoSchema:
        with self.session_factory() as session:
            model = ReferenceVideoModel(
                **data.model_dump()
            )

            session.add(model)

            try:
                session.commit()
                session.refresh(model)
            except IntegrityError:
                session.rollback()
                raise

            return ReferenceVideoSchema.model_validate(model)

    def get_by_id(
        self,
        reference_id: str,
    ) -> ReferenceVideoSchema | None:
        with self.session_factory() as session:
            model = session.get(
                ReferenceVideoModel,
                reference_id,
            )

            if model is None:
                return None

            return ReferenceVideoSchema.model_validate(model)

    def get_by_project(
        self,
        project_id: str,
    ) -> list[ReferenceVideoSchema]:
        with self.session_factory() as session:
            statement = (
                select(ReferenceVideoModel)
                .where(
                    ReferenceVideoModel.project_id == project_id
                )
                .order_by(
                    ReferenceVideoModel.created_at.desc()
                )
            )

            models = session.scalars(statement).all()

            return [
                ReferenceVideoSchema.model_validate(model)
                for model in models
            ]

    def delete(
        self,
        reference_id: str,
    ) -> bool:
        with self.session_factory() as session:
            model = session.get(
                ReferenceVideoModel,
                reference_id,
            )

            if model is None:
                return False

            session.delete(model)
            session.commit()

            return True
