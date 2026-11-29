from pydantic import BaseModel


class VideoUploadResponse(BaseModel):
    video_id: str
    filename: str
    content_type: str
    size: int
    status: str
