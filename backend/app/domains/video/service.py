import asyncio
import hashlib
import json
import logging
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

from app.core.config import settings
from app.core.runtime.analysis_cache import AnalysisCache
from app.core.runtime.resource_manager import resource_slot
from app.core.security.file_validator import FileValidator
from app.core.security.path_validator import validate_storage_path
from app.domains.video.analysis.progress import AnalysisProgressReporter
from app.domains.video.audio_extractor import AudioExtractor
from app.domains.video.audio_transcriber import AudioTranscriber
from app.domains.video.context.builder import UnifiedContextBuilder
from app.domains.video.context.schemas import UnifiedVideoContext
from app.domains.video.intelligence_analyzer import (
    VideoIntelligenceAnalyzer,
)
from app.domains.video.scene_detector import KEYFRAME_DIR, SceneDetector
from app.domains.video.schemas import VideoIntelligenceResponse
from app.domains.video.visual_analyzer import VisualAnalyzer
from fastapi import HTTPException, UploadFile

logger = logging.getLogger(__name__)

STORAGE_DIR = Path(__file__).resolve().parents[3] / "storage" / "videos"
AUDIO_DIR = (
    Path(__file__).resolve().parents[3]
    / "storage"
    / "audio"
)
ANALYSIS_DIR = (
    Path(__file__).resolve().parents[3]
    / "storage"
    / "analysis"
)

audio_extractor = AudioExtractor()
audio_transcriber = AudioTranscriber()

ALLOWED_EXTENSIONS = {".mp4", ".mov", ".webm"}
MAX_FILE_SIZE = 500 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024

def save_analysis_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

def save_analysis_result(video_id: str, filename: str, data: dict[str, Any]) -> None:
    output_dir = ANALYSIS_DIR / video_id
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / filename

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=2,
        )

class VideoService:
    def __init__(self) -> None:
        self.analysis_cache = AnalysisCache(
            cache_dir=ANALYSIS_DIR / "cache",
        )
        self.video_validator = FileValidator(
            allowed_extensions=set(settings.allowed_video_extensions),
            max_file_size=settings.max_video_size,
        )

    def _report_progress(
        self,
        reporter: AnalysisProgressReporter | None,
        stage: str,
        progress: int,
        message: str,
    ) -> None:
        if reporter is not None:
            reporter.report(stage=stage, progress=progress, message=message)

    def _validate_video_id(self, video_id: str) -> None:
        try:
            UUID(video_id)
        except ValueError as exc:
            raise HTTPException(
                status_code=400,
                detail="Invalid video ID.",
            ) from exc
    
    def _get_video_path(self, video_id: str) -> Path:
        self._validate_video_id(video_id)

        files = list(STORAGE_DIR.glob(f"{video_id}.*"))

        if not files:
            raise HTTPException(
                status_code=404,
                detail="Video not found.",
            )
        return files[0]

    def _build_analysis_result(
        self,
        video_id: str,
        metadata: dict,
        output_refs: list[str],
    ) -> dict:
        return {
            "video_id": video_id,
            "status": "completed",
            "has_audio": metadata["has_audio"],
            "output_refs": output_refs,
        }
    
    def _save_analysis_error(
        self,
        video_id: str,
        stage: str,
        error: Exception,
    ) -> None:
        error_path = ANALYSIS_DIR / video_id / "errors.json"

        errors = []

        if error_path.exists():
            try:
                with error_path.open(encoding="utf-8") as file:
                    stored_data = json.load(file)
                
                if isinstance(stored_data, dict):
                    errors = stored_data.get("errors", [])
                elif isinstance(stored_data, list):
                    errors = stored_data
                
                if not isinstance(errors, list):
                    errors = []

            except (json.JSONDecodeError, OSError):
                errors = []

        errors.append(
            {
                "stage": stage,
                "error_type": type(error).__name__,
                "message": str(error),
            }
        )

        save_analysis_json(
            error_path,
            {"errors": errors},
        )

    async def upload_video(self, file: UploadFile) -> dict:
        extension = Path(file.filename or "").suffix.lower()

        await self.video_validator.validate(file)
        
        STORAGE_DIR.mkdir(parents=True, exist_ok=True)

        video_id = str(uuid4())
        file_path = validate_storage_path(
            STORAGE_DIR,
            f"{video_id}{extension}",
        )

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

        
        await self.video_validator.validate_video_file(file_path)
        
        return {
            "video_id": video_id,
            "filename": file.filename,
            "content_type": file.content_type or "application/octet-stream",
            "size": size,
            "status": "uploaded",
        }
    
    def get_video_metadata(self, video_id: str) -> dict:
        video_path = self._get_video_path(video_id)
        cache_key = self.analysis_cache.create_cache_key(
            video_path=video_path,
            stage="metadata",
        )

        cached_result = self.analysis_cache.get(cache_key)

        if cached_result is not None:
            return {
                **cached_result,
                "video_id": video_id,
            }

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
                (
                "format=duration:"
                "stream=codec_type,codec_name,width,height,"
                "avg_frame_rate,r_frame_rate,nb_frames"
                ),
                "-of", "json",
                str(video_path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )

        if result.returncode != 0:
            print("FFprobe stderr:", result.stderr)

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
            (stream for stream in streams if stream.get("codec_type") == "video"),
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
        
        result = {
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

        self.analysis_cache.set(
            cache_key,
            result,
        )

        return result
    
    def detect_video_scenes(self, video_id: str) -> dict:
        video_path = self._get_video_path(video_id)
        detector = SceneDetector()

        keyframe_dir = KEYFRAME_DIR / video_id
        manifest_path = keyframe_dir / "scene.json"

        cache_version = json.dumps(
            {
                "algorithm": "pyav-frame-difference-v2",
                "threshold": detector.threshold,
                "min_scene_len": detector.min_scene_len,
                "keyframe_size": [768, 768],
            },
            sort_keys=True,
        )

        cache_key = self.analysis_cache.create_cache_key(
            video_path=video_path,
            stage="scene_detection",
            version=cache_version,
        )

        cached_result = self.analysis_cache.get(cache_key)

        if cached_result is not None:
            scenes = cached_result.get("scenes", [])

            keyframes_exist = all(
                (keyframe_dir / scene["keyframe_filename"]).is_file()
                for scene in scenes
                if scene.get("keyframe_filename")
            )

            if (
                isinstance(scenes, list)
                and keyframes_exist
                and manifest_path.is_file()
            ):  
                logger.info(
                    "Scene detection cache hit: video_id=%s, scenes=%d",
                    video_id,
                    len(scenes),
                )

                return {
                    "video_id": video_id,
                    "scene_count": len(scenes),
                    "scenes": scenes,
                }

        try:
            with resource_slot("media", f"scene_detection:{video_id}"):
                scenes = detector.detect(
                    video_path=video_path,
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
        
        self.analysis_cache.set(cache_key,{"scenes":scenes})
        
        return {
            "video_id": video_id,
            "scene_count": len(scenes),
            "scenes": scenes,
        }
    
    def analyze_video_visuals(self, video_id: str) -> dict:
        video_path = self._get_video_path(video_id)

        cache_key = self.analysis_cache.create_cache_key(
            video_path=video_path,
            stage="visual_analysis",
            version=settings.vision_model,
        )

        cached_result = self.analysis_cache.get(cache_key)

        if cached_result is not None:
            # cache is keyed by content: same bytes may belong to another video_id
            cached_result = {**cached_result, "video_id": video_id}
            save_analysis_result(
                video_id,
                "visual_analysis.json",
                cached_result,
            )
            return cached_result
        
        keyframe_dir = (
            Path(__file__).resolve().parents[3]
            / "storage"
            / "keyframes"
            / video_id
        )

        manifest_path = keyframe_dir / "scene.json"

        if not manifest_path.exists():
            raise HTTPException(
                status_code=404,
                detail="Scene detection results not found. Run scene detection first.",
            )
        
        with manifest_path.open("r", encoding="utf-8") as file:
            scenes = json.load(file)
        
        analyzer = VisualAnalyzer()
        analyzed_scenes = []

        with resource_slot("ai", f"visual_analysis:{video_id}"):
            for scene in scenes:
                image_path = keyframe_dir / scene["keyframe_filename"]

                if not image_path.exists():
                    continue

                try:
                    analysis = analyzer.analyze(image_path)
                except ValueError as exc:
                    raise HTTPException(
                        status_code=422,
                        detail=str(exc)
                    ) from exc

                analyzed_scenes.append(
                    {
                        "scene_number": scene["scene_number"],
                        "start_seconds": scene["start_seconds"],
                        "end_seconds": scene["end_seconds"],
                        "keyframe_filename": scene["keyframe_filename"],
                        "analysis": analysis.model_dump(),
                    }
                )

        result = {
            "video_id": video_id,
            "scene_count": len(analyzed_scenes),
            "scenes": analyzed_scenes,
        }

        save_analysis_json(
            KEYFRAME_DIR / video_id / "visual_analysis.json",
            result,
        )

        self.analysis_cache.set(
            cache_key,
            result,
        )

        save_analysis_result(
            video_id,
            "visual_analysis.json",
            result,
        )
        
        return result
    
    async def analyze_video_audio(self, video_id: str) -> dict:
        video_path = self._get_video_path(video_id)
        cache_key = self.analysis_cache.create_cache_key(
            video_path=video_path,
            stage="audio_transcription",
            version=f"{settings.whisper_model_size}:beam{settings.whisper_beam_size}",
        )

        cached_result = self.analysis_cache.get(cache_key)

        if cached_result is not None:
            cached_result = {**cached_result, "video_id": video_id}
            save_analysis_result(
                video_id,
                "transcription.json",
                cached_result,
            )
            return cached_result

        if not self.get_video_metadata(video_id)["has_audio"]:
            # no audio track: empty transcript, not an error (matches analyze_video)
            return {
                "video_id": video_id,
                "language": None,
                "language_probability": None,
                "transcript": "",
                "segments": [],
            }

        audio_path = AUDIO_DIR / f"{video_id}.wav"

        try:
            if not audio_path.exists():
                await asyncio.to_thread(
                    audio_extractor.extract,
                    video_path=video_path,
                    output_path=audio_path,
                )
        except RuntimeError as exc:
            raise HTTPException(
                status_code=422,
                detail=str(exc),
            ) from exc

        result = await asyncio.to_thread(
            audio_transcriber.transcribe,
            audio_path,
        )
        result["video_id"] = video_id

        save_analysis_json(
            AUDIO_DIR / f"{video_id}.json",
            result,
        )

        save_analysis_result(
            video_id,
            "transcription.json",
            result,
        )

        self.analysis_cache.set(cache_key, result)

        return result
    
    def analyze_video_intelligence(self, video_id: str, metadata: dict | None = None,) -> dict:
        video_path = self._get_video_path(video_id)

        # builder requires these; standalone endpoints don't persist them (both cached)
        save_analysis_result(
            video_id,
            "metadata.json",
            metadata or self.get_video_metadata(video_id),
        )
        save_analysis_result(
            video_id,
            "scenes.json",
            self.detect_video_scenes(video_id),
        )

        context = UnifiedContextBuilder(
            analysis_dir=ANALYSIS_DIR,
        ).build(video_id)

        context_data = context.model_dump()

        input_hash = hashlib.sha256(
            json.dumps(
                context_data,
                sort_keys=True,
                ensure_ascii=False,
            ).encode("utf-8")
        ).hexdigest()

        cache_version = hashlib.sha256(
            json.dumps(
                {
                    "model": settings.llm_model,
                    "input_hash": input_hash,
                },
                sort_keys=True,
            ).encode("utf-8")
        ).hexdigest()

        cache_key = self.analysis_cache.create_cache_key(
            video_path=video_path,
            stage="intelligence_analysis",
            version=cache_version,
        )

        cached_result = self.analysis_cache.get(cache_key)

        if cached_result is not None:
            save_analysis_result(
                video_id,
                "intelligence.json",
                cached_result,
            )
            return cached_result

        analyzer = VideoIntelligenceAnalyzer()
        with resource_slot("llm", f"intelligence_analysis:{video_id}"):
            result = analyzer.analyze(context_data)

        self.analysis_cache.set(
            cache_key,
            result,
        )

        save_analysis_result(
            video_id,
            "intelligence.json",
            result,
        )

        return result

    def analyze_video(
        self,
        video_id: str,
        progress_reporter: AnalysisProgressReporter | None = None,
    ) -> dict:
        metadata = self.get_video_metadata(video_id)

        save_analysis_result(
            video_id,
            "metadata.json",
            metadata,
        )

        output_refs = [
            f"analysis:{video_id}:metadata",
        ]

        scene_result = self.detect_video_scenes(video_id)

        save_analysis_result(
            video_id,
            "scenes.json",
            scene_result,
        )

        output_refs.append(
            f"analysis:{video_id}:scenes"
        )

        self._report_progress(
            progress_reporter,
            stage="scene_detection",
            progress=15,
            message="Scene detection completed.",
        )

        self.analyze_video_visuals(video_id)

        output_refs.append(
            f"analysis:{video_id}:visual"
        )

        self._report_progress(
            progress_reporter,
            stage="visual_analysis",
            progress=40,
            message="Visual analysis completed.",
        )

        if metadata["has_audio"]:
            # sync Celery task: no running loop here
            asyncio.run(self.analyze_video_audio(video_id))

            output_refs.append(
                f"analysis:{video_id}:audio"
            )
        
        self.analyze_video_intelligence(video_id, metadata,)

        output_refs.append(
            f"analysis:{video_id}:intelligence"
        )

        self._report_progress(
            progress_reporter,
            stage="video_intelligence",
            progress=100,
            message="Video intelligence analysis completed.",
        )

        return self._build_analysis_result(
            video_id=video_id,
            metadata=metadata,
            output_refs=output_refs,
        )

    async def analyze_video_async(self, video_id: str) -> dict:
        try:
            # slots live inside the stage methods, shared with Celery and the router
            metadata = await asyncio.to_thread(
                self.get_video_metadata,
                video_id,
            )
        except Exception as exc:
            self._save_analysis_error(
                video_id=video_id,
                stage="metadata",
                error=exc
            )
            raise

        save_analysis_result(
            video_id,
            "metadata.json",
            metadata,
        )

        output_refs = [
            f"analysis:{video_id}:metadata",
        ]

        try:
            scene_result = await asyncio.to_thread(
                self.detect_video_scenes,
                video_id,
            )
        except Exception as exc:
            self._save_analysis_error(
                video_id=video_id,
                stage="scene_detection",
                error=exc,
            )
            raise

        save_analysis_result(
            video_id,
            "scenes.json",
            scene_result,
        )

        output_refs.append(
            f"analysis:{video_id}:scenes"
        )

        try:
            await asyncio.to_thread(
                self.analyze_video_visuals,
                video_id,
            )
        except Exception as exc:
            self._save_analysis_error(
                video_id=video_id,
                stage="visual_analysis",
                error=exc,
            )
            raise

        output_refs.append(
            f"analysis:{video_id}:visual"
        )

        if metadata["has_audio"]:
            try:
                await self.analyze_video_audio(video_id)
            except Exception as exc:
                self._save_analysis_error(
                    video_id=video_id,
                    stage="audio_analysis",
                    error=exc,
                )
                raise

            output_refs.append(
                f"analysis:{video_id}:audio"
            )

        try:
            await asyncio.to_thread(
                self.analyze_video_intelligence,
                video_id,
                metadata,
            )
        except Exception as exc:
            self._save_analysis_error(
                video_id=video_id,
                stage="intelligence_analysis",
                error=exc,
            )
            raise

        output_refs.append(
            f"analysis:{video_id}:intelligence"
        )

        return self._build_analysis_result(
            video_id=video_id,
            metadata=metadata,
            output_refs=output_refs,
        )      

    def get_video_production_inputs(
        self,
        video_id: str,
    ) -> tuple[UnifiedVideoContext, VideoIntelligenceResponse]:
        self._get_video_path(video_id)

        analysis_dir = ANALYSIS_DIR / video_id
        intelligence_path = analysis_dir / "intelligence.json"

        if not intelligence_path.is_file():
            raise HTTPException(
                status_code=404,
                detail="Video intelligence results not found. Run video analysis first.",
            )

        try:
            with intelligence_path.open("r", encoding="utf-8") as file:
                intelligence_data = json.load(file)
            
            intelligence = VideoIntelligenceResponse.model_validate(
                intelligence_data
            )

            context = UnifiedContextBuilder(
                analysis_dir=ANALYSIS_DIR,
            ).build(video_id)
        
        except (json.JSONDecodeError, ValueError) as exc:
            raise HTTPException(
                status_code=422,
                detail="Failed to load video production inputs"
            ) from exc
        
        return context, intelligence
