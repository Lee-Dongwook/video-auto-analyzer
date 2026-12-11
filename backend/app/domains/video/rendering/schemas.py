from typing import Literal

from pydantic import BaseModel, Field, model_validator

SubtitleMode = Literal["burn_in", "sidecar", "both", "none"]

class RenderRequest(BaseModel):

    timeline_id: str = Field(min_length=1)

    output_filename: str = Field(
        default="rendered_video.mp4",
        min_length=1,
    )

    video_codec: Literal["libx264", "libx265"] = "libx264"
    audio_codec: Literal["aac"] = "aac"

    width: int | None = Field(default=None, gt=0)
    height: int | None = Field(default=None, gt=0)

    fps: float | None = Field(default=None, gt=0, le=120)

    subtitle_mode: SubtitleMode = "both"

    subtitle_font_size: int = Field(default=32, gt=0)
    subtitle_position: Literal["top", "center", "bottom"] = "bottom"

    @model_validator(mode="after")
    def validate_resolution(self):
        if (self.width is None) != (self.height is None):
            raise ValueError(
                "Width and height must be provided together."
            )

        return self
    
class RenderResult(BaseModel):
    timeline_id: str

    output_path: str
    subtitle_path: str | None = None

    duration_seconds: float = Field(ge=0)
    file_size_bytes: int = Field(ge=0)

    video_codec: str
    audio_codec: str

    subtitle_mode: SubtitleMode

class RenderProgress(BaseModel):
    stage: Literal[
        "preparing",
        "building_filter",
        "rendering",
        "finalizing",
    ]

    progress: int = Field(ge=0, le=100)
    message: str

    
