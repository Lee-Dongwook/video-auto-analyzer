from pathlib import Path

from app.core.runtime.analysis_cache import AnalysisCache


def test_analysis_cache_stores_and_loads_result(
    tmp_path: Path,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.core.runtime.analysis_cache.settings.enable_analysis_cache",
        True,
    )

    cache = AnalysisCache(cache_dir=tmp_path)

    key = "metadata-test-key"
    expected = {
        "duration_seconds": 120.5,
        "width": 1920,
        "height": 1080,
    }

    cache.set(key, expected)

    result = cache.get(key)

    assert result == expected
    assert (tmp_path / f"{key}.json").exists()


def test_analysis_cache_returns_none_when_cache_does_not_exist(
    tmp_path: Path,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.core.runtime.analysis_cache.settings.enable_analysis_cache",
        True,
    )

    cache = AnalysisCache(cache_dir=tmp_path)

    result = cache.get("missing-cache-key")

    assert result is None


def test_analysis_cache_does_not_store_when_disabled(
    tmp_path: Path,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.core.runtime.analysis_cache.settings.enable_analysis_cache",
        False,
    )

    cache = AnalysisCache(cache_dir=tmp_path)

    cache.set("disabled-cache-key", {"duration_seconds": 120.5})

    assert not (tmp_path / "disabled-cache-key.json").exists()
    assert cache.get("disabled-cache-key") is None


def test_analysis_cache_key_is_stable_for_same_video(
    tmp_path: Path,
):
    video_path = tmp_path / "sample.mp4"
    video_path.write_bytes(b"sample-video-content")

    cache = AnalysisCache(cache_dir=tmp_path / "cache")

    first_key = cache.create_cache_key(
        video_path=video_path,
        stage="visual_analysis",
        version="qwen2.5vl:3b",
    )

    second_key = cache.create_cache_key(
        video_path=video_path,
        stage="visual_analysis",
        version="qwen2.5vl:3b",
    )

    assert first_key == second_key


def test_analysis_cache_key_changes_when_version_changes(
    tmp_path: Path,
):
    video_path = tmp_path / "sample.mp4"
    video_path.write_bytes(b"sample-video-content")

    cache = AnalysisCache(cache_dir=tmp_path / "cache")

    first_key = cache.create_cache_key(
        video_path=video_path,
        stage="visual_analysis",
        version="qwen2.5vl:3b",
    )

    second_key = cache.create_cache_key(
        video_path=video_path,
        stage="visual_analysis",
        version="qwen2.5vl:7b",
    )

    assert first_key != second_key
