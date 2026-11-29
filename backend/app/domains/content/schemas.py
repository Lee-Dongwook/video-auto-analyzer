from pydantic import BaseModel, Field


class TitleGenerationRequest(BaseModel):
    video_description: str = Field(
        min_length=10,
        description="Description of the video content",
    )
    tone: str = Field(
        default="engaging",
        description="Desired tone of the titles",
    )
    count: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Number of titles to generate",
    )


class TitleGenerationResponse(BaseModel):
    titles: list[str]
