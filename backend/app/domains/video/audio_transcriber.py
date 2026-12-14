from functools import cached_property
from pathlib import Path

from app.core.config import settings
from app.core.runtime.resource_manager import resource_slot
from faster_whisper import WhisperModel


class AudioTranscriber:
    def __init__(
        self,
        model_size: str | None = None,
        device: str = "cpu",
        compute_type: str = "int8",
    ):
        self.model_size = model_size or settings.whisper_model_size
        self.device = device
        self.compute_type = compute_type

    @cached_property
    def model(self) -> WhisperModel:
        # lazy: API/Celery processes that never transcribe don't hold Whisper in RAM
        return WhisperModel(
            self.model_size,
            device=self.device,
            compute_type=self.compute_type,
            cpu_threads=settings.whisper_cpu_threads,
        )

    def transcribe(self, audio_path: Path) -> dict:
        with resource_slot("ai", f"transcription:{audio_path.stem}"):
            segments, info = self.model.transcribe(
                str(audio_path),
                beam_size=settings.whisper_beam_size,
                vad_filter=True,
            )
            # segments is a lazy generator: decoding happens while iterating
            segments = list(segments)

        results = []
        full_text = []

        for segment in segments:
            text = segment.text.strip()

            if not text:
                continue

            results.append(
                {
                    "start_seconds": round(segment.start, 3),
                    "end_seconds": round(segment.end, 3),
                    "text": text,
                }
            )

            full_text.append(text)

        return {
            "language": info.language,
            "language_probability": round(
                info.language_probability,
                4,
            ),
            "transcript": " ".join(full_text),
            "segments": results,
        }
