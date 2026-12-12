from uuid import UUID

from app.domains.timeline.schemas import TimelineSchema


class InMemoryTimelineRepository:
    def __init__(self) -> None:
        self._timelines: dict[UUID, TimelineSchema] = {}

    def create(self, timeline: TimelineSchema) -> TimelineSchema:
        if timeline.id in self._timelines:
            raise ValueError("Timeline already exists")
        
        stored_timeline = timeline.model_copy(deep=True)
        self._timelines[timeline.id] = stored_timeline

        return stored_timeline.model_copy(deep=True)

    def get(self, timeline_id: UUID) -> TimelineSchema | None:
        timeline = self._timelines.get(timeline_id)

        if timeline is None:
            return None
        
        return timeline.model_copy(deep=True)

    def update(self, timeline: TimelineSchema) -> TimelineSchema:
        if timeline.id not in self._timelines:
            raise ValueError("Timeline not found")

        stored_timeline = timeline.model_copy(deep=True)
        self._timelines[timeline.id] = stored_timeline

        return stored_timeline.model_copy(deep=True)

    def delete(self, timeline_id: UUID) -> None:
        if timeline_id not in self._timelines:
            raise ValueError("Timeline not found")

        del self._timelines[timeline_id]
