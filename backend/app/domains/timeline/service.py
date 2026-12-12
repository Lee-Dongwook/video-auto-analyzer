import json
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import HTTPException

from app.domains.timeline.schemas import (
    ClipSchema,
    ClipType,
    CreateTrackRequest,
    MoveClipRequest,
    RenameTimelineRequest,
    ReorderClipRequest,
    ReorderTrackRequest,
    SceneSegmentSchema,
    SplitClipRequest,
    TimelineSchema,
    TrackSchema,
    TrackType,
    TransferClipRequest,
    TrimClipRequest,
)

from app.domains.timeline.repositories import (
    InMemoryTimelineRepository,
    TimelineRepository,
)


class TimelineService:
    def __init__(self, repository: TimelineRepository | None = None) -> None:
        self.repository = repository or InMemoryTimelineRepository()
    
    def _validate_clip_overlap(
        self,
        track: TrackSchema,
        new_clip: ClipSchema,
    ) -> None:
        for existing_clip in track.clips:
            overlaps = (
                new_clip.timeline_start < existing_clip.timeline_end
                and existing_clip.timeline_start < new_clip.timeline_end
            )

            if overlaps:
                raise ValueError(
                    f"Clip overlaps with existing clip: {existing_clip.id}"
                )
    
    def create_timeline(self, timeline: TimelineSchema) -> TimelineSchema:
        return self.repository.create(timeline)
    
    def get_timeline(
        self,
        timeline_id: UUID,
    ) -> TimelineSchema:
        timeline = self.repository.get(timeline_id)

        if timeline is None:
            raise ValueError("Timeline not found")
        
        return timeline

    def update_timeline(
        self,
        timeline_id: UUID,
        timeline: TimelineSchema,
    ) -> TimelineSchema:
        if timeline.id != timeline_id:
            raise ValueError("Timeline ID mismatch")
        
        if self.repository.get(timeline_id) is None:
            raise ValueError("Timeline not found")

        return self.repository.update(timeline)
    
    def delete_timeline(
        self,
        timeline_id: UUID,
    ) -> None:
        self.repository.delete(timeline_id)
    
    def add_track(
        self,
        timeline_id: UUID,
        request: CreateTrackRequest,
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        if timeline is None:
            raise HTTPException(
                status_code=404,
                detail="Timeline not found.",
            )
        
        new_track = TrackSchema(
            name=request.name,
            type=request.type,
        )

        updated_timeline = timeline.model_copy(
            update={"tracks": [*timeline.tracks, new_track]}
        )

        return self.repository.update(updated_timeline)
    
    def delete_track(
        self,
        timeline_id: UUID,
        track_id: UUID,
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        if timeline is None:
            raise HTTPException(
                status_code=404,
                detail="Timeline not found.",
            )
        
        tracks = [
            track
            for track in timeline.tracks
            if track.id != track_id
        ]

        if len(tracks) == len(timeline.tracks):
            raise HTTPException(
                status_code=404,
                detail="Track not found.",
            )
        
        updated_timeline = timeline.model_copy(
            update={"tracks": tracks}
        )

        return self.repository.update(updated_timeline)
    
    def reorder_track(
        self,
        timeline_id: UUID,
        track_id: UUID,
        request: ReorderTrackRequest,
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        if timeline is None:
            raise HTTPException(
                status_code=404,
                detail="Timeline not found.",
            )
        
        tracks = list(timeline.tracks)

        current_index = next(
            (
                index
                for index, track in enumerate(tracks)
                if track.id == track_id
            ),
            None,
        )

        if current_index is None:
            raise HTTPException(
                status_code=404,
                detail="Track not found.",
            )
        
        if request.target_index >= len(tracks):
            raise HTTPException(
                status_code=422,
                detail="Target index is out of range.",
            )
        
        track = tracks.pop(current_index)
        tracks.insert(request.target_index, track)

        updated_timeline = timeline.model_copy(
            update={"tracks": tracks}
        )

        return self.repository.update(updated_timeline)

    def add_clip(
        self,
        timeline_id: UUID,
        track_id: UUID,
        clip: ClipSchema,
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        track = next(
            (
                item for item in timeline.tracks if item.id == track_id
            ),
            None,
        )

        if track is None:
            raise ValueError("Track not found")
        
        if clip.type != track.type:
            raise ValueError(
                f"{clip.type.value} clip cannot be added "
                f"to {track.type.value} track"
            )
        self._validate_clip_overlap(track, clip)
        
        updated_track = track.model_copy(
            update={"clips": [*track.clips, clip]}
        )

        updated_tracks = [
            updated_track if item.id == track_id else item
            for item in timeline.tracks
        ]

        updated_timeline = timeline.model_copy(
            update={"tracks": updated_tracks}
        )

        return self.repository.update(updated_timeline)

    def remove_clip(
        self,
        timeline_id: UUID,
        track_id: UUID,
        clip_id: UUID,
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        track = next(
            (item for item in timeline.tracks if item.id == track_id),
            None,
        )

        if track is None:
            raise ValueError("Track not found")
        
        updated_clips = [
            clip for clip in track.clips
            if clip.id != clip_id
        ]
        if len(updated_clips) == len(track.clips):
            raise ValueError("Clip not found")
        
        updated_track = track.model_copy(
            update={"clips": updated_clips}
        )

        updated_tracks = [
            updated_track if item.id == track_id else item
            for item in timeline.tracks
        ]

        updated_timeline = timeline.model_copy(
            update={"tracks": updated_tracks}
        )
        
        return self.repository.update(updated_timeline)

    def move_clip(
        self,
        timeline_id: UUID,
        track_id: UUID,
        clip_id: UUID,
        request: MoveClipRequest,
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        track = next(
            (item for item in timeline.tracks if item.id == track_id),
            None,
        )

        if track is None:
            raise HTTPException(
                status_code=404,
                detail="Track not found.",
            )
        
        clip_index = next(
            (
                index
                for index, clip in enumerate(track.clips)
                if clip.id == clip_id
            ),
            None,
        )

        if clip_index is None:
            raise HTTPException(
                status_code=404,
                detail="Clip not found.",
            )
        
        clips = list(track.clips)
        clips[clip_index] = clips[clip_index].model_copy(
            update={"timeline_start": request.timeline_start}
        )

        updated_track = track.model_copy(update={"clips": clips})

        updated_tracks = [
            updated_track if item.id == track_id else item
            for item in timeline.tracks
        ]

        updated_timeline = timeline.model_copy(
            update={"tracks": updated_tracks}
        )

        return self.repository.update(updated_timeline)
    
    def add_scenes_as_clips(
        self,
        timeline_id: UUID,
        track_id: UUID,
        source_video_id: UUID,
        scenes: list[SceneSegmentSchema],
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        track = next(
            (item for item in timeline.tracks if item.id == track_id),
            None,
        )

        if track is None:
            raise ValueError("Track not found")
        
        if track.type != TrackType.VIDEO:
            raise ValueError("Scenes can only be added to video tracks")

        validation_track = track.model_copy(
            update={"clips": list(track.clips)}
        )

        new_clips = []

        for scene in scenes:
            clip = ClipSchema(
                source_video_id=source_video_id,
                type=ClipType.VIDEO,
                source_start=scene.start_seconds,
                source_end=scene.end_seconds,
                timeline_start=scene.start_seconds,
            )

            self._validate_clip_overlap(validation_track, clip)

            validation_track.clips.append(clip)
            new_clips.append(clip)
        
        updated_track = track.model_copy(
            update={"clips": [*track.clips, *new_clips]}
        )

        updated_tracks = [
            updated_track if item.id == track_id else item
            for item in timeline.tracks
        ]

        updated_timeline = timeline.model_copy(
            update={"tracks": updated_tracks}
        )

        return self.repository.update(updated_timeline)
    
    def create_timeline_from_scene_file(
        self,
        project_id: UUID,
        source_video_id: UUID,
        scene_file: Path,
        name: str = "AI Generated Timeline",
    ) -> TimelineSchema:
        if not scene_file.is_file():
            raise FileNotFoundError(
                f"Scene manifest not found: {scene_file}"
            )
        
        with scene_file.open("r", encoding="utf-8") as file:
            scene_data = json.load(file)
        
        if not isinstance(scene_data, list):
            raise ValueError("Scene manifest must contain a list")
        
        scenes = [
            SceneSegmentSchema.model_validate(item)
            for item in scene_data
        ]

        track = TrackSchema(
            name="Video Track 1",
            type=TrackType.VIDEO,
        )

        for scene in scenes:
            clip = ClipSchema(
                source_video_id=source_video_id,
                type=ClipType.VIDEO,
                source_start=scene.start_seconds,
                source_end=scene.end_seconds,
                timeline_start=scene.start_seconds,
            )

            self._validate_clip_overlap(track, clip)
            track.clips.append(clip)
        
        timeline = TimelineSchema(
            project_id=project_id,
            name=name,
            tracks=[track],
        )

        return self.create_timeline(timeline)

    def trim_clip(
        self,
        timeline_id: UUID,
        track_id: UUID,
        clip_id: UUID,
        request: TrimClipRequest,
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        if timeline is None:
            raise HTTPException(
                status_code=404,
                detail="Timeline not found.",
            )

        track = next(
            (track for track in timeline.tracks if track.id == track_id),
            None,
        )

        if track is None:
            raise HTTPException(
                status_code=404,
                detail="Track not found.",
            )

        clip_index = next(
            (
                index
                for index, clip in enumerate(track.clips)
                if clip.id == clip_id
            ),
            None,
        )

        if clip_index is None:
            raise HTTPException(
                status_code=404,
                detail="Clip not found."
            )
        
        clip = track.clips[clip_index]

        updated_clip = clip.model_copy(
            update={
                "source_start": request.source_start,
                "source_end": request.source_end,
            }
        )

        validation_track = track.model_copy(
            update={
                "clips": [
                    item
                    for item in track.clips
                    if item.id != clip_id
                ]
            }
        )

        self._validate_clip_overlap(validation_track, updated_clip)

        updated_clips = list(track.clips)
        updated_clips[clip_index] = updated_clip

        updated_track = track.model_copy(
            update={"clips": updated_clips}
        )

        updated_tracks = [
            updated_track if item.id == track_id else item
            for item in timeline.tracks
        ]

        updated_timeline = timeline.model_copy(
            update={"tracks": updated_tracks}
        )

        return self.repository.update(updated_timeline)

    def split_clip(
        self,
        timeline_id: UUID,
        track_id: UUID,
        clip_id: UUID,
        request: SplitClipRequest,
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        if timeline is None:
            raise HTTPException(
                status_code=404,
                detail="Timeline not found.",
            )

        track = next(
            (item for item in timeline.tracks if item.id == track_id),
            None,
        )

        if track is None:
            raise HTTPException(
                status_code=404,
                detail="Track not found.",
            )
        
        clip_index = next(
            (
                index
                for index, item in enumerate(track.clips)
                if item.id == clip_id
            ),
            None,
        )

        if clip_index is None:
            raise HTTPException(
                status_code=404,
                detail="Clip not found.",
            )
        
        clip = track.clips[clip_index]

        if not (
            clip.timeline_start < request.split_at < clip.timeline_end
        ):
            raise HTTPException(
                status_code=422,
                detail="Split point must be inside the clip.",
            )
        
        left_duration = request.split_at - clip.timeline_start

        source_split_at = clip.source_start + left_duration

        left_clip = clip.model_copy(
            update={
                "source_end": source_split_at,
            }
        )

        right_clip = clip.model_copy(
            update={
                "id": uuid4(),
                "source_start": source_split_at,
                "timeline_start": request.split_at,
            }
        )

        updated_clips = list(track.clips)
        updated_clips[clip_index:clip_index+1] = [
            left_clip,
            right_clip,
        ]

        updated_track = track.model_copy(
            update={"clips": updated_clips}
        )

        updated_tracks = [
            updated_track if item.id == track_id else item
            for item in timeline.tracks
        ]

        updated_timeline = timeline.model_copy(
            update={"tracks": updated_tracks}
        )

        return self.repository.update(updated_timeline)

    def reorder_clip(
        self,
        timeline_id: UUID,
        track_id: UUID,
        clip_id: UUID,
        request: ReorderClipRequest,
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        if timeline is None:
            raise HTTPException(
                status_code=404,
                detail="Timeline not found.",
            )
        
        track = next(
            (item for item in timeline.tracks if item.id == track_id),
            None,
        )

        if track is None:
            raise HTTPException(
                status_code=404,
                detail="Track not found.",
            )
        
        clips = list(track.clips)

        current_index = next(
            (
                index
                for index, clip in enumerate(clips)
                if clip.id == clip_id
            ),
            None,
        )

        if current_index is None:
            raise HTTPException(
                status_code=404,
                detail="Clip not found.",
            )
        
        if request.target_index >= len(clips):
            raise HTTPException(
                status_code=422,
                detail="Target index is out of range.",
            )
        
        clip = clips.pop(current_index)
        clips.insert(request.target_index, clip)

        timeline_cursor = 0.0
        updated_clips = []

        for item in clips:
            updated_clips.append(
                item.model_copy(
                    update={"timeline_start": timeline_cursor}
                )
            )
            timeline_cursor += item.duration
        
        updated_track = track.model_copy(
            update={"clips": updated_clips}
        )

        updated_tracks = [
            updated_track if item.id == track_id else item
            for item in timeline.tracks
        ]

        updated_timeline = timeline.model_copy(
            update={"tracks": updated_tracks}
        )

        return self.repository.update(updated_timeline)
    
    def rename_timeline(
        self,
        timeline_id: UUID,
        request: RenameTimelineRequest,
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        updated_timeline = timeline.model_copy(
            update={"name": request.name.strip()}
        )

        return self.repository.update(updated_timeline)
    
    def transfer_clip(
        self,
        timeline_id: UUID,
        source_track_id: UUID,
        clip_id: UUID,
        request: TransferClipRequest,
    ) -> TimelineSchema:
        timeline = self.get_timeline(timeline_id)

        source_track = next(
            (track for track in timeline.tracks if track.id == source_track_id),
            None,
        )

        target_track = next(
            (track for track in timeline.tracks if track.id == request.target_track_id),
            None,
        )

        if source_track is None or target_track is None:
            raise HTTPException(status_code=404, detail="Track not found.")
        
        clip = next(
            (clip for clip in source_track.clips if clip.id == clip_id),
            None,
        )

        if clip is None:
            raise HTTPException(status_code=404, detail="Clip not found.")
        
        if clip.type != target_track.type:
            raise HTTPException(
                status_code=422,
                detail="Clip type does not match target track type.",
            )
        
        if source_track_id == request.target_track_id:
            raise HTTPException(
                status_code=422,
                detail="Source and target tracks must be different.",
            )
        
        moved_clip = clip.model_copy(
            update={"timeline_start": request.timeline_start}
        )

        validation_track = target_track.model_copy(
            update={"clips": list(target_track.clips)}
        )

        self._validate_clip_overlap(validation_track, moved_clip)

        updated_tracks = []

        for track in timeline.tracks:
            if track.id == source_track_id:
                updated_tracks.append(
                    track.model_copy(
                        update={
                            "clips": [
                                item for item in track.clips if item.id != clip_id
                            ]
                        }
                    )
                )
            elif track.id == request.target_track_id:
                updated_tracks.append(
                    track.model_copy(
                        update={"clips": [*track.clips, moved_clip]}
                    )
                )
            else:
                updated_tracks.append(track)
        
        updated_timeline = timeline.model_copy(
            update={"tracks": updated_tracks}
        )

        return self.repository.update(updated_timeline)
