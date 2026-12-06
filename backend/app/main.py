from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.lifespan import lifespan
from app.core.config import settings
from app.core.logging import setup_logging
from app.core.middleware.request_id import RequestIDMiddleware
from app.core.middleware.request_logging import RequestLoggingMiddleware
from app.core.middleware.security import SecurityHeadersMiddleware
from app.core.exception_handlers import register_exception_handlers


setup_logging()

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    description="AI-powered video analysis and content generation",
    version="0.1.0",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)

app.include_router(
    api_router,
    prefix="/api/v1",
)



@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "ai-video-platform",
    }
