
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.domains.timeline.models import (
    TimelineClipModel,
    TimelineModel,
    TimelineTrackModel,
)
from app.domains.timeline.schemas import (
    ClipSchema,
    ClipType,
    TimelineSchema,
    TrackSchema,
    TrackType,
)
from app.infrastructure.database.session import get_session_factory


class PostgresTimelineRepository:
    def __init__(
        self,
        session_factory: sessionmaker | None = None,
    ) -> None:
        self.session_factory = (
            session_factory or get_session_factory()
        )

    @staticmethod
    def _to_schema(model: TimelineModel) -> TimelineSchema:
        return TimelineSchema(
            id=UUID(model.id),
            project_id=UUID(model.project_id),
            name=model.name,
            tracks=[
                TrackSchema(
                    id=UUID(track.id),
                    name=track.name,
                    type=TrackType(track.type),
                    clips=[
                        ClipSchema(
                            id=UUID(clip.id),
                            source_video_id=UUID(clip.source_video_id),
                            source_start=clip.source_start,
                            source_end=clip.source_end,
                            timeline_start=clip.timeline_start,
                            type=ClipType(clip.type),
                        )
                        for clip in track.clips
                    ],
                )
                for track in model.tracks
            ],
        )

    @staticmethod
    def _to_model(timeline: TimelineSchema) -> TimelineModel:
        return TimelineModel(
            id=str(timeline.id),
            project_id=str(timeline.project_id),
            name=timeline.name,
            tracks=[
                TimelineTrackModel(
                    id=str(track.id),
                    name=track.name,
                    type=track.type.value,
                    position=track_index,
                    clips=[
                        TimelineClipModel(
                            id=str(clip.id),
                            source_video_id=str(clip.source_video_id),
                            source_start=clip.source_start,
                            source_end=clip.source_end,
                            timeline_start=clip.timeline_start,
                            type=clip.type.value,
                            position=clip_index,
                        )
                        for clip_index, clip in enumerate(track.clips)
                    ],
                )
                for track_index, track in enumerate(timeline.tracks)
            ],
        )

    def create(self, timeline: TimelineSchema) -> TimelineSchema:
        with self.session_factory() as session:
            with session.begin():
                model = self._to_model(timeline)
                session.add(model)
                session.flush()

                return self._to_schema(model)

    def get(self, timeline_id: UUID) -> TimelineSchema | None:
        with self.session_factory() as session:
            statement = (
                select(TimelineModel)
                .where(TimelineModel.id == str(timeline_id))
            )

            model = session.scalar(statement)

            if model is None:
                return None

            return self._to_schema(model)

    def update(self, timeline: TimelineSchema) -> TimelineSchema:
        with self.session_factory() as session:
            with session.begin():
                model = session.scalar(
                    select(TimelineModel).where(
                        TimelineModel.id == str(timeline.id)
                    )
                )

                if model is None:
                    raise ValueError("Timeline not found")

                model.project_id = str(timeline.project_id)
                model.name = timeline.name

                # 기존 Track과 Clip을 제거하고 전달받은 구조로 재구성
                model.tracks.clear()

                for track_index, track in enumerate(timeline.tracks):
                    track_model = TimelineTrackModel(
                        id=str(track.id),
                        name=track.name,
                        type=track.type.value,
                        position=track_index,
                        clips=[
                            TimelineClipModel(
                                id=str(clip.id),
                                source_video_id=str(clip.source_video_id),
                                source_start=clip.source_start,
                                source_end=clip.source_end,
                                timeline_start=clip.timeline_start,
                                type=clip.type.value,
                                position=clip_index,
                            )
                            for clip_index, clip in enumerate(track.clips)
                        ],
                    )

                    model.tracks.append(track_model)

                session.flush()

                return self._to_schema(model)

    def delete(self, timeline_id: UUID) -> None:
        with self.session_factory() as session:
            with session.begin():
                model = session.get(
                    TimelineModel,
                    str(timeline_id),
                )

                if model is None:
                    raise ValueError("Timeline not found")

                session.delete(model)
