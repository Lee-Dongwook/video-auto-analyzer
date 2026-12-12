
import subprocess

from app.infrastructure.ffmpeg.exceptions import (
    FFmpegExecutionError,
    FFmpegNotFoundError,
    FFmpegTimeoutError,
)


class FFmpegRunner:
    def __init__(
        self,
        executable: str = "ffmpeg",
        timeout: int = 3600,
    ) -> None:
        self.executable = executable
        self.timeout = timeout

    def run(
        self,
        command: list[str],
    ) -> subprocess.CompletedProcess[str]:
        command = [
            self.executable if arg == "ffmpeg" else arg
            for arg in command
        ]

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                check=False,
            )

        except FileNotFoundError as exc:
            raise FFmpegNotFoundError(
                f"FFmpeg executable not found: {self.executable}"
            ) from exc

        except subprocess.TimeoutExpired as exc:
            raise FFmpegTimeoutError(
                f"FFmpeg execution timed out after {self.timeout} seconds"
            ) from exc

        if result.returncode != 0:
            raise FFmpegExecutionError(
                message="FFmpeg execution failed",
                return_code=result.returncode,
                stderr=result.stderr,
            )

        return result
