
from app.domains.discovery.content.schemas import (
    ContentMetadata,
    ResolvedContent,
)
from app.domains.discovery.references.repositories.base import (
    ReferenceVideoRepository,
)
from app.domains.discovery.references.schemas import (
    ReferenceVideoCreate,
    ReferenceVideoSchema,
)


class ReferenceVideoService:
    def __init__(
        self,
        repository: ReferenceVideoRepository,
    ):
        self.repository = repository

    def save_reference(
        self,
        project_id: str,
        content: ResolvedContent,
        metadata: ContentMetadata,
    ) -> ReferenceVideoSchema:
        existing_references = self.repository.get_by_project(project_id)

        existing = next(
            (
                reference
                for reference in existing_references
                if reference.platform == content.platform
                and reference.content_id == content.content_id
            ),
            None,
        )

        if existing:
            return existing

        data = ReferenceVideoCreate(
            project_id=project_id,
            platform=content.platform,
            content_id=content.content_id,
            source_url=content.original_url,
            title=metadata.title,
            description=metadata.description,
            channel_name=metadata.channel_name,
            thumbnail_url=metadata.thumbnail_url,
            duration_seconds=metadata.duration_seconds,
            published_at=metadata.published_at,
            view_count=metadata.view_count,
        )

        return self.repository.create(data)

    def get_project_references(
        self,
        project_id: str,
    ) -> list[ReferenceVideoSchema]:
        return self.repository.get_by_project(project_id)

    def get_reference(
        self,
        reference_id: str,
    ) -> ReferenceVideoSchema | None:
        return self.repository.get_by_id(reference_id)

    def delete_reference(
        self,
        reference_id: str,
    ) -> bool:
        return self.repository.delete(reference_id)
