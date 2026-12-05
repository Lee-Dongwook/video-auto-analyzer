import json
import pytest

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


def test_analysis_cache_ignores_corrupted_json(
    tmp_path: Path,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.core.runtime.analysis_cache.settings.enable_analysis_cache",
        True,
    )

    cache = AnalysisCache(cache_dir=tmp_path)

    cache_path = tmp_path / "corrupted-key.json"
    cache_path.write_text(
        "{ invalid json",
        encoding="utf-8",
    )

    result = cache.get("corrupted-key")

    assert result is None


def test_analysis_cache_uses_atomic_write(
    tmp_path: Path,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.core.runtime.analysis_cache.settings.enable_analysis_cache",
        True,
    )

    cache = AnalysisCache(cache_dir=tmp_path)

    key = "atomic-test"
    expected = {"status": "completed"}

    cache.set(key, expected)

    cache_path = tmp_path / f"{key}.json"

    assert cache_path.exists()

    with cache_path.open(encoding="utf-8") as file:
        assert json.load(file) == expected
        
    assert list(tmp_path.glob("*.tmp")) == []


def test_analysis_cache_cleans_temp_file_on_write_failure(
    tmp_path: Path,
    monkeypatch,
):
    monkeypatch.setattr(
        "app.core.runtime.analysis_cache.settings.enable_analysis_cache",
        True,
    )

    cache = AnalysisCache(cache_dir=tmp_path)

    def fail_dump(*args, **kwargs):
        raise OSError("Disk write failed")

    monkeypatch.setattr(
        "app.core.runtime.analysis_cache.json.dump",
        fail_dump,
    )

    with pytest.raises(OSError, match="Disk write failed"):
        cache.set("failed-write", {"status": "completed"})

    assert not (tmp_path / "failed-write.tmp").exists()
