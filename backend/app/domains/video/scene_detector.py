import subprocess
import json
from pathlib import Path

from scenedetect import ContentDetector, SceneManager, open_video

KEYFRAME_DIR = (
    Path(__file__).resolve().parents[3]
    / "storage"
    / "keyframes"
)

class SceneDetector:
    def __init__(self, threshold: float = 27.0):
        self.threshold = threshold
    
    def detect(self, video_path: Path, video_id: str) -> list[dict]:
        video = open_video(str(video_path))

        scene_manager = SceneManager()
        scene_manager.add_detector(
            ContentDetector(
                threshold=self.threshold,
                min_scene_len=15,
            )
        )

        scene_manager.detect_scenes(video=video)
        scene_list = scene_manager.get_scene_list()

        output_dir = KEYFRAME_DIR / video_id
        output_dir.mkdir(parents=True, exist_ok=True)

        scenes = []

        for index, (start, end) in enumerate(scene_list, start=1):
            start_seconds = start.get_seconds()
            end_seconds = end.get_seconds()
            midpoint = (start_seconds + end_seconds) / 2

            filename = f"scene {index:03d}.jpg"
            keyframe_path = output_dir / filename

            self._extract_keyframe(
                video_path=video_path,
                timestamp=midpoint,
                output_path=keyframe_path,
            )

            scenes.append(
                {
                    "scene_number": index,
                    "start_seconds": round(start_seconds, 3),
                    "end_seconds": round(end_seconds, 3),
                    "duration_seconds": round(
                        end_seconds - start_seconds,
                        3,
                    ),
                    "keyframe_filename": filename,
                }
            )
        
        manifest_path = output_dir / "scene.json"

        with manifest_path.open("w", encoding="utf-8") as file:
            json.dump(scenes, file, ensure_ascii=False, indent=2)

        return scenes

    def _extract_keyframe(
        self,
        video_path: Path,
        timestamps: list[float],
        output_dir: Path,
    ) -> list[str]:
        if not timestamps:
            return []
        
        output_pattern = output_dir / "scene_%03d.jpg"

        select_filter = "+".join(
            f"eq(t,{timestamp})"
            for timestamp in timestamps
        )

        subprocess.run(
            [
                "ffmpeg",
                "-i",
                str(video_path),
                "-vf",
                (
                    f"select='{select_filter}',"
                    "scale=768:-2"
                ),
                "-vsync",
                "0",
                "-q:v",
                "3",
                "-threads",
                "2",
                "-y",
                str(output_pattern),
            ],
            capture_output=True,
            check=True,
            timeout=120,
        )

        return [
            f"scene_{index:03d}.jpg"
            for index in range(1, len(timestamps) + 1)
        ]
