from typing import Protocol
from uuid import UUID

from app.domains.timeline.schemas import TimelineSchema


class TimelineRepository(Protocol):
    def create(self, timeline: TimelineSchema) -> TimelineSchema:
        ...
    
    def get(self, timeline_id: UUID) -> TimelineSchema | None:
        ...
    
    def update(self, timeline: TimelineSchema) -> TimelineSchema:
        ...
    
    def delete(self, timeline_id: UUID) -> None:
        ...
