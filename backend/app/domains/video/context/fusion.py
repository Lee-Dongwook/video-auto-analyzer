
from app.domains.video.context.schemas import (
    EvidenceReference,
    TranscriptContext,
    UnifiedVideoContext,
    VideoContextSegment,
    VisualContext,
)


class TemporalFusionEngine:

    def fuse(
        self,
        video_id: str,
        duration_seconds: float,
        scene_data: dict,
        visual_data: dict | None = None,
        audio_data: dict | None = None,
    ) -> UnifiedVideoContext:

        visual_data = visual_data or {}
        audio_data = audio_data or {}

        scenes = scene_data.get("scenes", [])
        visual_scenes = visual_data.get("scenes", [])
        audio_segments = audio_data.get("segments", [])

        visual_by_scene = {
            scene["scene_number"]: scene
            for scene in visual_scenes
        }

        sorted_audio_segments = sorted(
            audio_segments,
            key=lambda segment: segment["start_seconds"],
        )

        timeline = []

        sorted_scenes = sorted(
            scenes,
            key=lambda scene: scene["start_seconds"],
        )

        for scene in sorted_scenes:
            scene_number = scene["scene_number"]
            scene_start = scene["start_seconds"]
            scene_end = scene["end_seconds"]

            visual_scene = visual_by_scene.get(scene_number)

            visual_context = None
            evidence_refs = [
                EvidenceReference(
                    source="scenes",
                    locator=f"scene:{scene_number}",
                )
            ]

            semantic_tags = []

            if visual_scene is not None:
                analysis = visual_scene["analysis"]

                visual_context = VisualContext(
                    description=analysis["description"],
                    objects=analysis.get("objects", []),
                    actions=analysis.get("actions", []),
                    mood=analysis.get("mood", []),
                    tags=analysis.get("tags", []),
                    keyframe_filename=visual_scene.get(
                        "keyframe_filename"
                    ),
                )

                semantic_tags = list(
                    dict.fromkeys(
                        visual_context.tags
                        + visual_context.objects
                        + visual_context.actions
                    )
                )

                evidence_refs.append(
                    EvidenceReference(
                        source="visual_analysis",
                        locator=f"scene:{scene_number}",
                    )
                )

            matched_transcripts = []

            for index, segment in enumerate(
                sorted_audio_segments
            ):
                segment_start = segment["start_seconds"]
                segment_end = segment["end_seconds"]

                overlaps = (
                    segment_start < scene_end
                    and segment_end > scene_start
                )

                if not overlaps:
                    continue

                matched_transcripts.append(
                    TranscriptContext(
                        start_seconds=segment_start,
                        end_seconds=segment_end,
                        text=segment["text"],
                    )
                )

                evidence_refs.append(
                    EvidenceReference(
                        source="transcription",
                        locator=f"segment:{index}",
                    )
                )

            timeline.append(
                VideoContextSegment(
                    segment_id=f"{video_id}:scene:{scene_number}",
                    scene_number=scene_number,
                    start_seconds=scene_start,
                    end_seconds=scene_end,
                    visual=visual_context,
                    transcript_segments=matched_transcripts,
                    semantic_tags=semantic_tags,
                    evidence_refs=evidence_refs,
                )
            )

        return UnifiedVideoContext(
            video_id=video_id,
            duration_seconds=duration_seconds,
            language=audio_data.get("language"),
            timeline=timeline,
        )
