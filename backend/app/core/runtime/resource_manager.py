import fcntl
import logging
import os
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Literal

import psutil
from app.core.config import settings

logger = logging.getLogger(__name__)

LOCK_DIR = Path(__file__).resolve().parents[3] / "storage" / "locks"

SlotKind = Literal["media", "ai", "llm"]


def resource_snapshot() -> dict:
    memory = psutil.virtual_memory()
    swap = psutil.swap_memory()

    return {
        "cpu_percent": psutil.cpu_percent(interval=0.2),
        "memory_percent": memory.percent,
        "memory_available_mb": memory.available // (1024 * 1024),
        "swap_percent": swap.percent,
        "process_rss_mb": psutil.Process().memory_info().rss // (1024 * 1024),
    }


def _slot_names(kind: SlotKind) -> list[str]:
    # local: every heavy stage shares one slot (Whisper + Ollama + ffmpeg on one laptop).
    if settings.execution_profile == "local":
        return ["heavy-0"]

    limit = {
        "media": settings.max_media_workers,
        "ai": settings.max_ai_workers,
        "llm": settings.max_llm_concurrency,
    }[kind]

    return [f"{kind}-{i}" for i in range(max(limit, 1))]


def _acquire(names: list[str]) -> int:
    LOCK_DIR.mkdir(parents=True, exist_ok=True)

    while True:
        for name in names:
            fd = os.open(LOCK_DIR / f"{name}.lock", os.O_RDWR | os.O_CREAT)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return fd
            except BlockingIOError:
                os.close(fd)

        time.sleep(0.5)


def _wait_for_headroom(label: str) -> None:
    deadline = time.monotonic() + settings.resource_wait_timeout
    min_free = settings.min_free_memory_mb * 1024 * 1024

    while True:
        available = psutil.virtual_memory().available
        cpu = psutil.cpu_percent(interval=0.5)

        if available >= min_free and cpu <= settings.max_cpu_percent:
            return

        if time.monotonic() >= deadline:
            # ponytail: proceeds after timeout instead of failing; slot already caps our own load.
            logger.warning(
                "Resource wait timed out, proceeding: %s cpu=%.0f%% free=%dMB",
                label, cpu, available // (1024 * 1024),
            )
            return

        time.sleep(2)


@contextmanager
def resource_slot(kind: SlotKind, label: str) -> Iterator[None]:
    """Cross-process slot (flock) for heavy analysis work: API, agent and Celery share it."""
    requested = time.perf_counter()
    fd = _acquire(_slot_names(kind))

    try:
        _wait_for_headroom(label)
        started = time.perf_counter()

        try:
            yield
        finally:
            logger.info(
                "analysis stage=%s kind=%s waited=%.1fs ran=%.1fs resources=%s",
                label,
                kind,
                started - requested,
                time.perf_counter() - started,
                resource_snapshot(),
            )
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)
