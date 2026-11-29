
from fastapi import FastAPI

app = FastAPI(
    title="AI Video Platform API",
    description="AI-powered video analysis and content generation",
    version="0.1.0",
)


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "service": "ai-video-platform",
    }
