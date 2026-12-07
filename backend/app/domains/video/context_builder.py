class VideoContextBuilder:

    def build(
        self,
        video_id: str,
        duration_seconds: float,
        visual_data: dict,
        audio_data: dict | None = None,
    ) -> dict:
        timeline = []

        audio_data = audio_data or {}
        scenes = visual_data.get("scenes", [])

        segments = sorted(
            audio_data.get("segments", []),
            key=lambda segment: segment["start_seconds"]
        )

        for scene in scenes:
            scene_start = scene["start_seconds"]
            scene_end = scene["end_seconds"]

            analysis = scene["analysis"]

            matched_segments = []

            for segment in segments:
                segment_start = segment["start_seconds"]
                segment_end = segment["end_seconds"]

                # 두 시간 구간이 겹치는지 확인
                overlaps = (
                    segment_start < scene_end
                    and segment_end > scene_start
                )

                if overlaps:
                    matched_segments.append({
                        "start_seconds": segment_start,
                        "end_seconds": segment_end,
                        "text": segment["text"],
                    })

            timeline.append({
                "start_seconds": scene_start,
                "end_seconds": scene_end,
                "visual_description": analysis["description"],
                "objects": analysis.get("objects", []),
                "actions": analysis.get("actions", []),
                "mood": analysis.get("mood", []),
                "transcript": " ".join(matched_segments),
            })

        return {
            "video_id": video_id,
            "duration_seconds": duration_seconds,
            "language": audio_data.get("language"),
            "timeline": timeline,
        }
