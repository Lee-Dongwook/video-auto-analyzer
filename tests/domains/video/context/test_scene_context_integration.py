
import json
from fractions import Fraction

import av
import numpy as np

from app.domains.video import scene_detector
from app.domains.video.context.builder import UnifiedContextBuilder
from app.domains.video.scene_detector import SceneDetector


def create_test_video(path, fps: int = 10) -> None:
    """Create a video containing two visually distinct scenes."""
    container = av.open(str(path), mode="w")
    stream = container.add_stream("mpeg4", rate=fps)
    stream.width = 160
    stream.height = 90
    stream.pix_fmt = "yuv420p"

    colors = [
        (255, 0, 0),
        (0, 0, 255),
    ]

    frame_index = 0

    for color in colors:
        image = np.zeros((90, 160, 3), dtype=np.uint8)
        image[:, :] = color

        for _ in range(30):
            frame = av.VideoFrame.from_ndarray(
                image,
                format="rgb24",
            )
            frame.pts = frame_index
            frame.time_base = Fraction(1, fps)

            for packet in stream.encode(frame):
                container.mux(packet)

            frame_index += 1

    for packet in stream.encode():
        container.mux(packet)

    container.close()


def test_scene_detector_output_builds_unified_context(tmp_path, monkeypatch):
    video_id = "integration-test-video"
    video_path = tmp_path / "test_video.mp4"
    keyframe_root = tmp_path / "keyframes"
    keyframe_dir = keyframe_root / video_id
    analysis_dir = tmp_path / "analysis"
    analysis_video_dir = analysis_dir / video_id

    keyframe_dir.mkdir(parents=True)
    analysis_video_dir.mkdir(parents=True)

    # Isolate SceneDetector output from the real storage directory.
    monkeypatch.setattr(
        scene_detector,
        "KEYFRAME_DIR",
        keyframe_root,
    )

    create_test_video(video_path)

    detector = SceneDetector()
    scenes = detector.detect(
        video_path=video_path,
        video_id=video_id,
    )

    assert len(scenes) >= 2

    for scene in scenes:
        assert scene["scene_number"] >= 1
        assert scene["start_seconds"] >= 0
        assert scene["end_seconds"] > scene["start_seconds"]
        assert scene["duration_seconds"] > 0

        keyframe_path = keyframe_dir / scene["keyframe_filename"]
        assert keyframe_path.is_file()

    scene_result = {
        "video_id": video_id,
        "scene_count": len(scenes),
        "scenes": scenes,
    }

    (analysis_video_dir / "metadata.json").write_text(
        json.dumps({"duration_seconds": 6.0}),
        encoding="utf-8",
    )

    (analysis_video_dir / "scenes.json").write_text(
        json.dumps(scene_result, ensure_ascii=False),
        encoding="utf-8",
    )

    context = UnifiedContextBuilder(
        analysis_dir=analysis_dir,
    ).build(video_id)

    assert context.video_id == video_id
    assert context.duration_seconds == 6.0
    assert len(context.timeline) == len(scenes)

    for source_scene, context_segment in zip(
        scenes,
        context.timeline,
        strict=True,
    ):
        assert context_segment.scene_number == source_scene["scene_number"]
        assert context_segment.start_seconds == source_scene["start_seconds"]
        assert context_segment.end_seconds == source_scene["end_seconds"]
