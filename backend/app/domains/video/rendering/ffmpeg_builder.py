from pathlib import Path
from typing import Mapping

from app.domains.timeline.schemas import (
    ClipType,
    TimelineSchema,
    TrackType,
)
from app.domains.video.rendering.schemas import RenderRequest

class FFmpegCommandBuilder:
    def build(
        self,
        timeline: TimelineSchema,
        request: RenderRequest,
        source_paths: Mapping[str, Path],
        output_path: Path,
        subtitle_path: Path | None = None,
    ) -> list[str]:
        video_clips = self._get_video_clips(timeline)
        
        if not video_clips:
            raise ValueError("Timeline contains no video clips.")
        
        self._validate_clip_sequence(video_clips)

        source_ids = list(
            dict.fromkeys(clip.source_video_id for clip in video_clips)
        )

        missing_sources = [
            source_id
            for source_id in source_ids
            if source_id not in source_paths
        ]

        if missing_sources:
            raise ValueError(
                f"Missing source video paths: {missing_sources}"
            )
        
        command = ["ffmpeg", "-y"]
        input_indexes = {}

        for source_id in source_ids:
            input_indexes[source_id] = len(input_indexes)
            command.extend(["-i", str(source_paths[source_id])])
        
        filters = self._build_video_filters(
            video_clips=video_clips,
            input_indexes=input_indexes,
            request=request,
        )

        filters.append(
            f"{''.join(f'[v{i}]' for i in range(len(video_clips)))}"
            f"concat=n={len(video_clips)}:v=1:a=0[vout]"
        )

        if request.subtitle_mode in {"burn_in", "both"}:
            if subtitle_path is None:
                raise ValueError(
                    "subtitle_path is required for burn-in subtitles."
                )

            filters.append(
                self._build_subtitle_filter(
                    subtitle_path,
                    request.subtitle_font_size,
                    request.subtitle_position,
                )
            )
        
        output_label = (
            "[vsub]"
            if request.subtitle_mode in ("burn_in", "both")
            else "[vout]"
        )
        
        command.extend(
            [
                "-filter_complex",
                ";".join(filters),
                "-map",
                output_label,
                "-c:v",
                request.video_codec,
            ]
        )

        if request.fps is not None:
            command.extend(["-r", str(request.fps)])
        
        command.append(str(output_path))

        return command

    def _get_video_clips(self, timeline: TimelineSchema):
        clips = []

        for track in timeline.tracks:
            if track.type != TrackType.VIDEO:
                continue
            
            for clip in track.clips:
                if clip.type == ClipType.VIDEO:
                    clips.append(clip)
        
        return sorted(
            clips,
            key=lambda clip: clip.timeline_start,
        )

    def _validate_clip_sequence(self, clips) -> None:
       for clip in clips:
          if clip.source_end <= clip.source_start:
            raise ValueError(
                f"Invalid source range in clip: {clip.id}"
            )
        
       for previous, current in zip(clips, clips[1:]):
            if current.timeline_start < previous.timeline_end:
                raise ValueError(
                    "Overlapping clips cannot be rendered in v1."
                )
            
            if abs(
                current.timeline_start - previous.timeline_end
            ) > 0.001:
                raise ValueError(
                    "Timeline gaps are not supported by this renderer yet."
                )
            
    def _build_video_filters(
        self,
        video_clips,
        input_indexes: dict[str, int],
        request: RenderRequest,
    ) -> list[str]:
        filters = []

        for index, clip in enumerate(video_clips):
            input_index = input_indexes[clip.source_video_id]

            chain = [
                f"[{input_index}:v:0]",
                (
                    f"trim=start={clip.source_start}:"
                    f"end={clip.source_end}"
                ),
                "setpts=PTS-STARTPTS",
            ]

            if request.width and request.height:
                chain.extend(
                    [
                        (
                            f"scale={request.width}:{request.height}:"
                            "force_original_aspect_ratio=decrease"
                        ),
                        (
                            f"pad={request.width}:{request.height}:"
                            "(ow-iw)/2:(oh-ih)/2"
                        ),
                    ]
                )
            
            if request.fps is not None:
                chain.append(f"fps={request.fps}")
            
            chain.extend(
                [
                    "setsar=1",
                    f"[v{index}]",
                ]
            )

            filters.append(",".join(chain))
        
        return filters
    
    def _build_subtitle_filter(
        self,
        subtitle_path: Path,
        font_size: int,
        position: str,
    ) -> str:
        escaped_path = str(subtitle_path.resolve()).replace(
            "\\", "\\\\"
        ).replace(":", "\\:")

        alignment = {
            "top": 8,
            "center": 5,
            "bottom": 2,
        }[position]

        return (
            "[vout]subtitles="
            f"filename='{escaped_path}':"
            f"force_style='Fontsize={font_size},Alignment={alignment}'"
            "[vsub]"
        )
