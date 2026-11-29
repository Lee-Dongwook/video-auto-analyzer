import pytest

from app.domains.video.audio_transcriber import AudioTranscriber


@pytest.mark.integration
def test_audio_transcription():
    from pathlib import Path

    audio_path = Path("tests/fixtures/sample.wav")

    assert audio_path.exists()

    transcriber = AudioTranscriber()
    result = transcriber.transcribe(audio_path)

    print("\n========== Audio Transcription ==========")
    print("Language:", result["language"])
    print("Transcript:", result["transcript"])

    for segment in result["segments"]:
        print(
            f"[{segment['start_seconds']:.2f}s - "
            f"{segment['end_seconds']:.2f}s] "
            f"{segment['text']}"
        )

    assert isinstance(result["transcript"], str)
    assert isinstance(result["segments"], list)
