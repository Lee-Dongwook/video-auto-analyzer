import json
import shutil
import subprocess
from pathlib import Path
from uuid import UUID, uuid4

from app.core.security.path_validator import validate_storage_path
from app.domains.timeline.schemas import ClipType, TimelineSchema
from app.domains.timeline.service import TimelineService
from app.domains.video.service import STORAGE_DIR, VideoService
from app.domains.video.rendering.ffmpeg_builder import FFmpegCommandBuilder
from app.domains.video.rendering.schemas import RenderRequest, RenderResult

RENDER_DIR = STORAGE_DIR.parent / "renders"

class RenderingService:
    def __init__(
        self,
        timeline_service: TimelineService,
        video_service: VideoService | None = None,
        command_builder: FFmpegCommandBuilder | None = None,
    ) -> None:
        self.timeline_service = timeline_service
        self.video_service = video_service or VideoService()
        self.command_builder = command_builder or FFmpegCommandBuilder()
    
    def _get_timeline(self, timeline_id: str) -> TimelineSchema:
        try:
            parsed_id = UUID(timeline_id)
        except ValueError as exc:
            raise ValueError("Invalid timeline ID.") from exc
        
        return self.timeline_service.get_timeline(parsed_id)
    
    def _collect_source_paths(
        self,
        timeline: TimelineSchema,
    ) -> dict[str, Path]:
        source_paths: dict[str, Path] = {}

        for track in timeline.tracks:
            if track.type.value != "video":
                continue
            
            for clip in track.clips:
                if clip.type != ClipType.VIDEO:
                    continue
                
                source_video_id = str(clip.source_video_id)
                
                if source_video_id not in source_paths:
                    source_paths[source_video_id] = (
                        self.video_service._get_video_path(source_video_id)
                    )
        
        if not source_paths:
            raise ValueError("Timeline does not contain any video clips.")

        return source_paths
    
    def _probe_output(self, output_path: Path) -> dict:
        ffprobe_path = shutil.which("ffprobe")

        if not ffprobe_path:
            raise RuntimeError("ffprobe is not installed.")
        
        result = subprocess.run(
            [
                ffprobe_path,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-show_entries",
                "stream=codec_type,codec_name",
                "-of",
                "json",
                str(output_path)
            ],
            capture_output=True,
            text=True,
            check=False,
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"Failed to inspect rendered video: {result.stderr}"
            )
        
        return json.loads(result.stdout)
    
    def render(
        self,
        request: RenderRequest,
        subtitle_path: Path | None = None,
    ) -> RenderResult:
        timeline = self._get_timeline(request.timeline_id)
        source_paths = self._collect_source_paths(timeline)

        render_id = uuid4()
        output_dir = RENDER_DIR / str(render_id)
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = Path(request.output_filename).name

        if not filename:
            raise ValueError("Output filename is invalid.")
        
        output_path = validate_storage_path(
            output_dir,
            filename,
        )

        command = self.command_builder.build(
            timeline=timeline,
            request=request,
            source_paths=source_paths,
            output_path=output_path,
            subtitle_path=subtitle_path,
        )

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"FFmpeg rendering failed: {result.stderr[-3000:]}"
            )
        
        if not output_path.is_file():
            raise RuntimeError("FFmpeg completed without producing an output file.")

        metadata = self._probe_output(output_path)

        duration = float(
            metadata.get("format", {}).get("duration", 0)
        )

        streams = metadata.get("streams", [])

        video_stream = next(
            (
                stream for stream in streams
                if stream.get("codec_type") == "video"
            ),
            None,
        )

        audio_stream = next(
            (
                stream for stream in streams
                if stream.get("codec_type") == "audio"
            ),
            None,
        )

        if video_stream is None:
            raise RuntimeError("Rendered output does not contain a video stream.")

        actual_subtitle_path = (
            subtitle_path
            if subtitle_path is not None and subtitle_path.is_file()
            else None
        )

        return RenderResult(
            timeline_id=request.timeline_id,
            output_path=str(output_path),
            subtitle_path=(
                str(actual_subtitle_path)
                if actual_subtitle_path
                else None
            ),
            duration_seconds=duration,
            file_size_bytes=output_path.stat().st_size,
            video_codec=video_stream.get("codec_name", "unknown"),
            audio_codec=(
                audio_stream.get("codec_name", "unknown")
                if audio_stream
                else "none"
            ),
            subtitle_mode=request.subtitle_mode,
        )
