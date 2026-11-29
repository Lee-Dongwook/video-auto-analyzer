class VideoContextBuilder:

    def build(
        self,
        video_id: str,
        duration_seconds: float,
        visual_data: dict,
        audio_data: dict,
    ) -> dict:

        timeline = []

        for scene in visual_data["scenes"]:
            scene_start = scene["start_seconds"]
            scene_end = scene["end_seconds"]

            analysis = scene["analysis"]

            matched_segments = []

            for segment in audio_data["segments"]:
                segment_start = segment["start_seconds"]
                segment_end = segment["end_seconds"]

                # 두 시간 구간이 겹치는지 확인
                overlaps = (
                    segment_start < scene_end
                    and segment_end > scene_start
                )

                if overlaps:
                    matched_segments.append(segment["text"])

            timeline.append({
                "start_seconds": scene_start,
                "end_seconds": scene_end,
                "visual_description": analysis["description"],
                "objects": analysis["objects"],
                "actions": analysis["actions"],
                "mood": analysis["mood"],
                "transcript": " ".join(matched_segments),
            })

        return {
            "video_id": video_id,
            "duration_seconds": duration_seconds,
            "language": audio_data.get("language"),
            "timeline": timeline,
        }
