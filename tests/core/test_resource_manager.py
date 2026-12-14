import threading
import time

from app.core.runtime import resource_manager
from app.core.runtime.analysis_cache import AnalysisCache
from app.core.runtime.resource_manager import resource_slot


def _max_parallel(monkeypatch, tmp_path, profile: str, workers: int) -> int:
    monkeypatch.setattr(resource_manager, "LOCK_DIR", tmp_path)
    monkeypatch.setattr(resource_manager, "_wait_for_headroom", lambda label: None)
    monkeypatch.setattr(resource_manager, "resource_snapshot", lambda: {})
    monkeypatch.setattr(resource_manager.settings, "execution_profile", profile)
    monkeypatch.setattr(resource_manager.settings, "max_media_workers", workers)

    active = 0
    peak = 0
    guard = threading.Lock()

    def work():
        nonlocal active, peak
        with resource_slot("media", "test"):
            with guard:
                active += 1
                peak = max(peak, active)
            time.sleep(0.2)
            with guard:
                active -= 1

    threads = [threading.Thread(target=work) for _ in range(3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    return peak


def test_local_profile_runs_heavy_work_one_at_a_time(monkeypatch, tmp_path):
    assert _max_parallel(monkeypatch, tmp_path, "local", workers=3) == 1


def test_server_profile_allows_configured_parallelism(monkeypatch, tmp_path):
    assert _max_parallel(monkeypatch, tmp_path, "server", workers=2) == 2


def test_cache_key_changes_when_video_is_rewritten(tmp_path):
    video = tmp_path / "v.mp4"
    cache = AnalysisCache(cache_dir=tmp_path)

    video.write_bytes(b"a" * 10)
    first = cache.create_cache_key(video, "metadata")
    assert cache.create_cache_key(video, "metadata") == first

    video.write_bytes(b"b" * 11)
    assert cache.create_cache_key(video, "metadata") != first
