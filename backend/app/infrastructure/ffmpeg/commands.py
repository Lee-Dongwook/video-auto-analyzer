
from pathlib import Path

from app.domains.rendering.schemas import (
    RenderFormat,
    RenderQuality,
    RenderResolution,
    RenderRequest,
)

from app.domains.timeline.schemas import (
    ClipType,
    TimelineSchema,
    TrackType,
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

def build_timeline_render_command(
    timeline: TimelineSchema,
    request: RenderRequest,
    source_paths: dict[str, Path],
    output_path: str | Path,
) -> list[str]:
    video_tracks = [
        track
        for track in timeline.tracks
        if track.type == TrackType.VIDEO
        and track.clips
    ]

    if not video_tracks:
        raise ValueError("Timeline has no video clips")

    if len(video_tracks) > 1:
        raise NotImplementedError(
            "Multiple video track composition is not supported yet"
        )

    audio_clips = [
        clip
        for track in timeline.tracks
        if track.type == TrackType.AUDIO
        for clip in track.clips
        if clip.type == ClipType.AUDIO
    ]

    if audio_clips:
        raise NotImplementedError(
            "Separate audio track rendering is not supported yet"
        )

    clips = sorted(
        [
            clip
            for clip in video_tracks[0].clips
            if clip.type == ClipType.VIDEO
        ],
        key=lambda clip: clip.timeline_start,
    )

    if not clips:
        raise ValueError("Timeline has no video clips")

    # 현재 MVP에서는 Clip 사이의 공백이나 겹침을 허용하지 않는다.
    cursor = 0.0

    for clip in clips:
        if abs(clip.timeline_start - cursor) > 0.001:
            raise ValueError(
                "Video clips must be contiguous and non-overlapping"
            )

        cursor = clip.timeline_end

    # 원본 영상 ID별 FFmpeg 입력 인덱스를 생성한다.
    input_indexes: dict[str, int] = {}

    command = ["ffmpeg", "-y"]

    for clip in clips:
        source_id = str(clip.source_video_id)

        if source_id not in source_paths:
            raise ValueError(
                f"Source video path not found: {source_id}"
            )

        if source_id not in input_indexes:
            input_indexes[source_id] = len(input_indexes)
            command.extend([
                "-i",
                str(source_paths[source_id]),
            ])

    width, height = RESOLUTION_MAP[request.resolution]

    filter_parts: list[str] = []
    video_labels: list[str] = []

    for index, clip in enumerate(clips):
        source_id = str(clip.source_video_id)
        input_index = input_indexes[source_id]

        label = f"v{index}"
        video_labels.append(f"[{label}]")

        filter_parts.append(
            f"[{input_index}:v:0]"
            f"trim=start={clip.source_start}:end={clip.source_end},"
            f"setpts=PTS-STARTPTS,"
            f"scale={width}:{height}:"
            f"force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,"
            f"fps={request.fps},"
            f"setsar=1"
            f"[{label}]"
        )

    filter_parts.append(
        f"{''.join(video_labels)}"
        f"concat=n={len(clips)}:v=1:a=0"
        f"[vout]"
    )

    command.extend([
        "-filter_complex",
        ";".join(filter_parts),
        "-map",
        "[vout]",
        "-an",
        "-c:v",
        CODEC_MAP[request.format],
        "-preset",
        PRESET_MAP[request.quality],
        "-crf",
        str(CRF_MAP[request.quality]),
    ])

    if request.format in (
        RenderFormat.MP4,
        RenderFormat.MOV,
    ):
        command.extend(["-pix_fmt", "yuv420p"])

    if request.format == RenderFormat.MP4:
        command.extend(["-movflags", "+faststart"])

    command.append(str(output_path))

    return command
