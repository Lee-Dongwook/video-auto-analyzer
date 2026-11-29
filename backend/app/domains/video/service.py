import json
import shutil
import subprocess

from fractions import Fraction
from pathlib import Path
from uuid import uuid4, UUID

from fastapi import HTTPException, UploadFile
from app.domains.video.scene_detector import SceneDetector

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
    
    def get_video_metadata(self, video_id: str) -> dict:
        try:
            UUID(video_id)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid video ID.",
            )
        
        files = list(STORAGE_DIR.glob(f"{video_id}.*"))

        if not files:
            raise HTTPException(
                status_code=404,
                detail="Video not found.",
            )
        
        ffprobe_path = shutil.which("ffprobe")

        if not ffprobe_path:
            raise HTTPException(
                status_code=500,
                detail="ffprobe is not installed.",
            )
        
        result = subprocess.run(
            [
                ffprobe_path,
                "-v", "error",
                "-show_entries",
                "format=duration:",
                "stream=codec_type,codec_name,width,height,avg_frame_rate,"
                "r_frame_rate,nb_frames",
                "-of", "json",
                str(files[0]),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )

        if result.returncode != 0:
            raise HTTPException(
                status_code=422,
                detail="Failed to analyze video metadata.",
            )
        
        try:
            metadata = json.loads(result.stdout)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=422,
                detail="Invalid metadata response from ffprobe.",
            )
        
        streams = metadata.get("streams", [])
        video_stream = next(
            (stream for stream in streams if stream.get("codec_types") == "video"),
            None,
        )

        if not video_stream:
            raise HTTPException(
                status_code=422,
                detail="No video stream found.",
            )
        
        duration = float(metadata.get("format", {}).get("duration",0))

        frame_rate = (
            video_stream.get("avg_frame_rate")
            or video_stream.get("r_frame_rate")
            or "0/1"
        )

        try:
            fps = float(Fraction(frame_rate))
        except (ValueError, ZeroDivisionError):
            fps = 0.0
        
        frame_count = video_stream.get("nb_frames")

        if frame_count and frame_count != "N/A":
            frame_count = int(frame_count)
        else:
            frame_count = round(duration * fps)
        
        return {
            "video_id": video_id,
            "duration_seconds": duration,
            "width": video_stream.get("width", 0),
            "height": video_stream.get("height", 0),
            "fps": fps,
            "frame_count": frame_count,
            "video_codec": video_stream.get("codec_name", "unknown"),
            "has_audio": any(
                stream.get("codec_type") == "audio"
                for stream in streams
            ),
        }
    
    def detect_video_scenes(self, video_id: str) -> dict:
        try:
            UUID(video_id)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid video ID.",
            )
        
        files = list(STORAGE_DIR.glob(f"{video_id}.*"))

        if not files:
            raise HTTPException(
                status_code=404,
                detail="Video not found.",
            )
        
        detector = SceneDetector()

        try:
            scenes = detector.detect(
                video_path=files[0],
                video_id=video_id,
            )
        except subprocess.TimeoutExpired:
            raise HTTPException(
                status_code=504,
                detail="Scene detection timed out.",
            )
        except subprocess.CalledProcessError:
            raise HTTPException(
                status_code=422,
                detail="Failed to extract keyframes.",
            )
        except Exception as exc:
            raise HTTPException(
                status_code=422,
                detail=f"Scene detection failed: {exc}",
            )
        
        return {
            "video_id": video_id,
            "scene_count": len(scenes),
            "scenes": scenes,
        }

