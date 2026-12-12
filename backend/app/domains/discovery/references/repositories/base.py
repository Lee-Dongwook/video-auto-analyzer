
from typing import Protocol

from app.domains.discovery.references.schemas import (
    ReferenceVideoCreate,
    ReferenceVideoSchema,
)


class ReferenceVideoRepository(Protocol):
    def create(
        self,
        data: ReferenceVideoCreate,
    ) -> ReferenceVideoSchema:
        ...

    def get_by_id(
        self,
        reference_id: str,
    ) -> ReferenceVideoSchema | None:
        ...

    def get_by_project(
        self,
        project_id: str,
    ) -> list[ReferenceVideoSchema]:
        ...

    def delete(
        self,
        reference_id: str,
    ) -> bool:
        ...
