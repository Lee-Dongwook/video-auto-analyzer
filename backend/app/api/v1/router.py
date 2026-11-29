from fastapi import APIRouter

from app.domains.content.router import router as content_router

api_router = APIRouter()

api_router.include_router(content_router)
