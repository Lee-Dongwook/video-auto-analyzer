from pathlib import Path

from faster_whisper import WhisperModel


class AudioTranscriber:
    def __init__(
        self,
        model_size: str = "base",
        device: str = "cpu",
        compute_type: str = "int8",
    ):
        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type,
        )

    def transcribe(self, audio_path: Path) -> dict:
        segments, info = self.model.transcribe(
            str(audio_path),
            beam_size=5,
            vad_filter=True,
        )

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
