from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile

STORAGE_DIR = Path(__file__).resolve().parents[3] / "storage" / "videos"

ALLOWED_EXTENSIONS = {".mp4", ".mov", ".webm"}
MAX_FILE_SIZE = 500 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024

class VideoService:
    async def upload_video(self, file: UploadFile) -> dict:
        extension = Path(file.filename or "").suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Unsupported video format."
            )
        
        STORAGE_DIR.mkdir(parents=True, exist_ok=True)

        video_id = str(uuid4())
        file_path = STORAGE_DIR / f"{video_id}{extension}"

        size = 0

        try:
            with file_path.open("wb") as buffer:
                while chunk := await file.read(CHUNK_SIZE):
                    size += len(chunk)

                    if size > MAX_FILE_SIZE:
                        raise HTTPException(
                            status_code=403,
                            detail="Video file exceeds the 500MB limit."
                        )
                    
                    buffer.write(chunk)
        except Exception:
            file_path.unlink(missing_ok=True)
            raise

        finally:
            await file.close()
        
        return {
            "video_id": video_id,
            "filename": file.filename,
            "content_type": file.content_type or "application/octet-stream",
            "size": size,
            "status": "uploaded",
        }
