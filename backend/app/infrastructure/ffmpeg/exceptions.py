
class FFmpegError(Exception):
    """Base exception for FFmpeg execution errors."""


class FFmpegNotFoundError(FFmpegError):
    """Raised when FFmpeg executable is not installed or unavailable."""


class FFmpegExecutionError(FFmpegError):
    """Raised when FFmpeg exits with a non-zero return code."""

    def __init__(
        self,
        message: str,
        return_code: int | None = None,
        stderr: str | None = None,
    ) -> None:
        super().__init__(message)
        self.return_code = return_code
        self.stderr = stderr


class FFmpegTimeoutError(FFmpegError):
    """Raised when FFmpeg execution exceeds the allowed time."""
