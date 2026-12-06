from fastapi import APIRouter

from app.domains.content.router import router as content_router
from app.domains.video.router import router as video_router
from app.domains.timeline.router import router as timeline_router
from app.domains.execution.router import router as execution_router
from app.domains.chat.router import router as chat_router
from app.api.v1.health import router as health_router

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(content_router)
api_router.include_router(video_router)
api_router.include_router(timeline_router)
api_router.include_router(execution_router)
api_router.include_router(chat_router)
