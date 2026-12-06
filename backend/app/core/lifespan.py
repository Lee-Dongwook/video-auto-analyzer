import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from app.core.config import settings

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup")

    async with AsyncSqliteSaver.from_conn_string(
        settings.checkpoint_db_path
    ) as checkpointer:
        await checkpointer.setup()

        logger.info("LangGraph checkpointer initialized.")
        try:
            yield
        finally:
            logger.info("Application shutdown")
