from app.api.routes.queue import router as queue_router
from app.api.v1.health import router as health_router
from app.domains.chat.router import router as chat_router
from app.domains.content.router import router as content_router
from app.domains.execution.router import router as execution_router
from app.domains.jobs.router import router as jobs_router
from app.domains.rendering.router import router as rendering_router
from app.domains.timeline.router import router as timeline_router
from app.domains.video.analysis.router import router as analysis_router
from app.domains.video.rendering.router import router as video_rendering_router
from app.domains.video.router import router as video_router
from app.domains.discovery.search.router import router as discovery_search_router
from app.domains.discovery.references.router import router as reference_router

from fastapi import APIRouter

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(content_router)
api_router.include_router(video_router)
api_router.include_router(timeline_router)
api_router.include_router(execution_router)
api_router.include_router(chat_router)
api_router.include_router(queue_router)
api_router.include_router(jobs_router)
api_router.include_router(analysis_router)
api_router.include_router(video_rendering_router)
api_router.include_router(rendering_router)
api_router.include_router(discovery_search_router)
api_router.include_router(reference_router)
