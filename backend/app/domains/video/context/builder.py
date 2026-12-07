
import json
from pathlib import Path
from typing import Any

from app.domains.video.context.fusion import TemporalFusionEngine
from app.domains.video.context.schemas import UnifiedVideoContext


class UnifiedContextBuilder:
    def __init__(
        self,
        analysis_dir: Path,
        fusion_engine: TemporalFusionEngine | None = None,
    ) -> None:
        self.analysis_dir = analysis_dir
        self.fusion_engine = fusion_engine or TemporalFusionEngine()

    
    def _load_artifact(
        self,
        video_id: str,
        filename: str,
        required: bool = False,
    ) -> dict[str, Any]:
        artifact_path = self.analysis_dir / video_id / filename

        if not artifact_path.exists():
            if required:
                raise FileNotFoundError(
                    f"Required analysis artifact not found: {filename}"
                )
            return {}
        
        try:
            with artifact_path.open(encoding="utf-8") as file:
                data = json.load(file)
        
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Invalid JSON artifact: {filename}"
            ) from exc
        
        if not isinstance(data, dict):
            raise ValueError(
                f"Analysis artifact must contain a JSON object: {filename}"
            )
        
        return data
    
    def build(self, video_id: str) -> UnifiedVideoContext:
        metadata = self._load_artifact(
            video_id,
            "metadata.json",
            required=True,
        )

        scene_data = self._load_artifact(
            video_id,
            "scenes.json",
            required=True,
        )

        visual_data = self._load_artifact(
            video_id,
            "visual_analysis.json",
        )

        audio_data = self._load_artifact(
            video_id,
            "transcription.json",
        )

        duration_seconds = metadata.get("duration_seconds")

        if duration_seconds is None:
            raise ValueError(
                "Video metadata is missing duration_seconds."
            )

        return self.fusion_engine.fuse(
            video_id=video_id,
            duration_seconds=duration_seconds,
            scene_data=scene_data,
            visual_data=visual_data,
            audio_data=audio_data,
        )

