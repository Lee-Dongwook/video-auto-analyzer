import json
from pathlib import Path

from scenedetect import ContentDetector, SceneManager, open_video, save_images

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

        scene_manager.detect_scenes(video=video, frame_skip=1,)
        # No cuts → whole video as one scene (default returns [])
        scene_list = scene_manager.get_scene_list(start_in_scene=True)

        output_dir = KEYFRAME_DIR / video_id
        output_dir.mkdir(parents=True, exist_ok=True)

        image_paths = save_images(
            scene_list=scene_list,
            video=video,
            num_images=1,
            image_extension="jpg",
            image_name_template="scene $SCENE_NUMBER",
            output_dir=str(output_dir),
            width=768,
            height=768,
            threading=True,
        )

        scenes = []

        for index, (start, end) in enumerate(scene_list, start=1):
            start_seconds = start.get_seconds()
            end_seconds = end.get_seconds()

            # save_images keys are 0-based in scenedetect 0.7
            filenames = image_paths.get(index - 1, [])

            if not filenames:
                continue
            
            filename = Path(filenames[0]).name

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
