
from pathlib import Path

from app.domains.rendering.schemas import (
    RenderFormat,
    RenderQuality,
    RenderResolution,
    RenderRequest,
)


RESOLUTION_MAP: dict[RenderResolution, tuple[int, int]] = {
    RenderResolution.SD_480P: (854, 480),
    RenderResolution.HD_720P: (1280, 720),
    RenderResolution.FULL_HD_1080P: (1920, 1080),
    RenderResolution.UHD_4K: (3840, 2160),
}


CRF_MAP: dict[RenderQuality, int] = {
    RenderQuality.LOW: 28,
    RenderQuality.MEDIUM: 23,
    RenderQuality.HIGH: 18,
}


PRESET_MAP: dict[RenderQuality, str] = {
    RenderQuality.LOW: "veryfast",
    RenderQuality.MEDIUM: "medium",
    RenderQuality.HIGH: "slow",
}


CODEC_MAP: dict[RenderFormat, str] = {
    RenderFormat.MP4: "libx264",
    RenderFormat.MOV: "libx264",
    RenderFormat.WEBM: "libvpx-vp9",
}


def build_render_command(
    input_path: str | Path,
    output_path: str | Path,
    request: RenderRequest,
) -> list[str]:
    width, height = RESOLUTION_MAP[request.resolution]

    input_file = str(input_path)
    output_file = str(output_path)

    command = [
        "ffmpeg",
        "-y",
        "-i", input_file,
        "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
               f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2",
        "-r", str(request.fps),
        "-c:v", CODEC_MAP[request.format],
    ]

    if request.format in (RenderFormat.MP4, RenderFormat.MOV):
        command.extend([
            "-preset", PRESET_MAP[request.quality],
            "-crf", str(CRF_MAP[request.quality]),
        ])
    else:
        command.extend([
            "-crf", str(CRF_MAP[request.quality]),
            "-b:v", "0",
        ])

    if request.format == RenderFormat.MP4:
        command.extend(["-pix_fmt", "yuv420p", "-movflags", "+faststart"])

    command.append(output_file)

    return command
