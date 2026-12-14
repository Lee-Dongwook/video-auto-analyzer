
import json
from pathlib import Path

import av
import numpy as np
import pytest
from PIL import Image

from app.domains.video import scene_detector as module
from app.domains.video.scene_detector import SceneDetector


def create_test_video(
    path: Path,
    frame_groups: list[tuple[int, tuple[int, int, int]]],
    fps: int = 10,
) -> None:
    """Generate a synthetic video with distinct color scenes."""
    from fractions import Fraction

    with av.open(str(path), mode="w") as container:
        stream = container.add_stream("mpeg4", rate=fps)
        stream.width = 160
        stream.height = 90
        stream.pix_fmt = "yuv420p"

        frame_index = 0
        time_base = Fraction(1, fps)

        for frame_count, color in frame_groups:
            for _ in range(frame_count):
                array = np.full(
                    (90, 160, 3),
                    color,
                    dtype=np.uint8,
                )

                frame = av.VideoFrame.from_ndarray(
                    array,
                    format="rgb24",
                )
                frame.pts = frame_index
                frame.time_base = time_base

                for packet in stream.encode(frame):
                    container.mux(packet)

                frame_index += 1

        for packet in stream.encode():
            container.mux(packet)


@pytest.fixture
def detector_environment(tmp_path, monkeypatch):
    keyframe_dir = tmp_path / "keyframes"
    monkeypatch.setattr(module, "KEYFRAME_DIR", keyframe_dir)

    video_path = tmp_path / "test.mp4"

    detector = SceneDetector(
        threshold=24.0,
        min_scene_len=5,
    )

    return detector, video_path, keyframe_dir


def test_detects_scene_transition(detector_environment):
    detector, video_path, keyframe_dir = detector_environment

    create_test_video(
        video_path,
        [
            (10, (255, 0, 0)),
            (10, (0, 0, 255)),
        ],
    )

    scenes = detector.detect(video_path, "test-video")

    assert len(scenes) == 2

    assert scenes[0]["scene_number"] == 1
    assert scenes[1]["scene_number"] == 2

    assert scenes[0]["start_seconds"] == pytest.approx(0.0)
    assert scenes[1]["start_seconds"] == pytest.approx(1.0)

    assert scenes[0]["end_seconds"] == pytest.approx(1.0)
    assert scenes[1]["end_seconds"] == pytest.approx(2.0)

    output_dir = keyframe_dir / "test-video"

    assert (output_dir / "scene_0001.jpg").exists()
    assert (output_dir / "scene_0002.jpg").exists()


def test_keeps_single_scene_without_transition(detector_environment):
    detector, video_path, keyframe_dir = detector_environment

    create_test_video(
        video_path,
        [
            (20, (120, 120, 120)),
        ],
    )

    scenes = detector.detect(video_path, "static-video")

    assert len(scenes) == 1
    assert scenes[0]["scene_number"] == 1

    assert scenes[0]["start_seconds"] == pytest.approx(0.0)
    assert scenes[0]["end_seconds"] == pytest.approx(2.0)

    keyframe = (
        keyframe_dir
        / "static-video"
        / scenes[0]["keyframe_filename"]
    )

    assert keyframe.exists()

    with Image.open(keyframe) as image:
        assert image.format == "JPEG"
        assert image.width <= 768
        assert image.height <= 768


def test_writes_scene_manifest(detector_environment):
    detector, video_path, keyframe_dir = detector_environment

    create_test_video(
        video_path,
        [
            (20, (120, 120, 120)),
        ],
    )

    scenes = detector.detect(video_path, "manifest-video")

    manifest_path = (
        keyframe_dir
        / "manifest-video"
        / "scene.json"
    )

    assert manifest_path.exists()

    saved_scenes = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    assert saved_scenes == scenes
