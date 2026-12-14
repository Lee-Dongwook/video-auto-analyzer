import json
from pathlib import Path

import av
import numpy as np
from app.core.config import settings
from PIL import Image

KEYFRAME_DIR = (
    Path(__file__).resolve().parents[3]
    / "storage"
    / "keyframes"
)

KEYFRAME_SIZE = (768, 768)
ANALYSIS_SIZE = (160, 90)

class SceneDetector:
    def __init__(self, threshold: float = 24.0, min_scene_len: int = 15):
        self.threshold = threshold
        self.min_scene_len = min_scene_len
    
    @staticmethod
    def _get_timestamp(frame: av.VideoFrame) -> float | None:
        if frame.time is not None:
            return float(frame.time)
        
        if frame.pts is not None and frame.time_base is not None:
            return float(frame.pts * frame.time_base)
        
        return None
    
    @staticmethod
    def _get_analysis_frame(frame: av.VideoFrame) -> np.ndarray:
        # swscale downscales in C: no full-resolution RGB copy per frame
        small = frame.reformat(
            width=ANALYSIS_SIZE[0],
            height=ANALYSIS_SIZE[1],
            format="rgb24",
            interpolation="BILINEAR",
        )

        return small.to_ndarray().astype(np.float32)
    
    def _calculate_difference(
        self,
        previous: np.ndarray,
        current: np.ndarray,
    ) -> float:
        difference = np.abs(previous - current)
        return float(np.mean(difference))

    @staticmethod
    def _save_keyframe(
        frame: av.VideoFrame,
        output_path: Path,
    ) -> None:
        image = Image.fromarray(
            frame.to_ndarray(format="rgb24")
        )

        image.thumbnail(
            KEYFRAME_SIZE,
            Image.Resampling.LANCZOS,
        )

        image.save(
            output_path,
            format="JPEG",
            quality=90,
            optimize=True,
        )
    
    def detect(self, video_path: Path, video_id: str) -> list[dict]:
        output_dir = KEYFRAME_DIR / video_id
        output_dir.mkdir(parents=True, exist_ok=True)

        scenes: list[dict] = []

        scene_number = 1
        scene_start = None
        scene_start_frame = None
        scene_frame_count = 0

        previous_analysis_frame = None
        last_timestamp = 0.0        

        with av.open(str(video_path)) as container:
            if not container.streams.video:
                raise ValueError(
                    f"No video stream found: {video_path}"
                )

            stream = container.streams.video[0]
            stream.thread_type = "AUTO"
            stream.thread_count = settings.ffmpeg_threads

            average_rate = stream.average_rate
            frame_duration = (
                1.0 / float(average_rate)
                if average_rate
                else 1.0 / 30.0
            )

            def finalize_scene(end_seconds: float) -> None:
                nonlocal scene_number
                nonlocal scene_start
                nonlocal scene_start_frame
                nonlocal scene_frame_count

                if scene_start is None or scene_start_frame is None:
                    return

                if end_seconds <= scene_start:
                    return
                
                keyframe_filename = (
                    f"scene_{scene_number:04d}.jpg"
                )

                keyframe_path = output_dir / keyframe_filename

                self._save_keyframe(
                    scene_start_frame,
                    keyframe_path,
                )

                scenes.append(
                    {
                        "scene_number": scene_number,
                        "start_seconds": round(scene_start, 3),
                        "end_seconds": round(end_seconds, 3),
                        "duration_seconds": round(
                            end_seconds - scene_start,
                            3,
                        ),
                        "keyframe_filename": keyframe_filename,
                    }
                )
                
                scene_number += 1
            
            for frame in container.decode(stream):
                timestamp = self._get_timestamp(frame)

                if timestamp is None:
                    continue
                
                last_timestamp = timestamp

                current_analysis_frame = (
                    self._get_analysis_frame(frame)
                )

                if scene_start is None:
                    scene_start = timestamp
                    scene_start_frame = frame
                    scene_frame_count = 1

                    previous_analysis_frame = (
                        current_analysis_frame
                    )
                    continue
                
                scene_frame_count += 1

                difference = self._calculate_difference(
                    previous_analysis_frame,
                    current_analysis_frame,
                )

                is_scene_cut = (
                    difference >= self.threshold
                    and scene_frame_count >= self.min_scene_len
                )

                if is_scene_cut:
                    finalize_scene(timestamp)

                    scene_start = timestamp
                    scene_start_frame = frame
                    scene_frame_count = 1
                
                previous_analysis_frame = current_analysis_frame
            
            if scene_start is not None:
                finalize_scene(last_timestamp + frame_duration)
        
        manifest_path = output_dir / "scene.json"

        with manifest_path.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                scenes,
                file,
                ensure_ascii=False,
                indent=2,
            )

        return scenes
