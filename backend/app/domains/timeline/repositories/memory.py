from uuid import UUID

from app.domains.timeline.schemas import TimelineSchema

class InMemoryTimelineRepository:
    def __init__(self) -> None:
        self._timelines: dict[UUID, TimelineSchema] = {}

    def create(self, timeline: TimelineSchema) -> TimelineSchema:
        if timeline.id in self._timelines:
            raise ValueError("Timeline already exists")

        self._timelines[timeline.id] = timeline
        return timeline

    def get(self, timeline_id: UUID) -> TimelineSchema | None:
        return self._timelines.get(timeline_id)

    def update(self, timeline: TimelineSchema) -> TimelineSchema:
        if timeline.id not in self._timelines:
            raise ValueError("Timeline not found")

        self._timelines[timeline.id] = timeline
        return timeline

    def delete(self, timeline_id: UUID) -> None:
        if timeline_id not in self._timelines:
            raise ValueError("Timeline not found")

        del self._timelines[timeline_id]
