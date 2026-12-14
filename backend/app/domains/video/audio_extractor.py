import shutil
import subprocess
from pathlib import Path

from app.core.config import settings
from app.core.runtime.resource_manager import resource_slot


class AudioExtractor:
    def extract(
        self,
        video_path: Path,
        output_path: Path,
    ) -> Path:
        ffmpeg_path = shutil.which("ffmpeg")

        if not ffmpeg_path:
            raise RuntimeError("ffmpeg is not installed.")

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        try:
            with resource_slot("media", f"audio_extraction:{video_path.stem}"):
                subprocess.run(
                    [
                        ffmpeg_path,
                        "-nostdin",
                        "-threads", str(settings.ffmpeg_threads),
                        "-i", str(video_path),
                        "-vn",
                        "-ac", "1",
                        "-ar", "16000",
                        "-c:a", "pcm_s16le",
                        "-y",
                        str(output_path),
                    ],
                    capture_output=True,
                    text=True,
                    check=True,
                    timeout=300,
                )
        except subprocess.TimeoutExpired as exc:
            output_path.unlink(missing_ok=True)
            raise RuntimeError("Audio extraction timed out.") from exc
        except subprocess.CalledProcessError as exc:
            output_path.unlink(missing_ok=True)
            raise RuntimeError("Failed to extract audio.") from exc

        return output_path
