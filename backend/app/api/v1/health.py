import asyncio
import shutil

from app.core.runtime.resource_manager import resource_snapshot
from fastapi import APIRouter

router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


@router.get("/live")
async def liveness():
    return {
        "status": "ok",
    }


@router.get("/resources")
async def resources():
    return await asyncio.to_thread(resource_snapshot)


@router.get("/ready")
async def readiness():
    checks = {
        "ffmpeg": shutil.which("ffmpeg") is not None,
        "ffprobe": shutil.which("ffprobe") is not None,
    }

    is_ready = all(checks.values())

    return {
        "status": "ready" if is_ready else "not_ready",
        "checks": checks,
    }
