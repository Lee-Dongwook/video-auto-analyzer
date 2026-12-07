import logging
from contextlib import asynccontextmanager
from pathlib import Path

from app.core.config import settings
from app.core.graph.builder import build_graph
from app.core.graph.runner import GraphRunner
from fastapi import FastAPI
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup")

    checkpoint_path = Path(settings.checkpoint_db_path)
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    
    async with AsyncSqliteSaver.from_conn_string(
        settings.checkpoint_db_path
    ) as checkpointer:
        await checkpointer.setup()

        app.state.checkpointer = checkpointer

        graph = build_graph(checkpointer=checkpointer)
        app.state.graph = graph
        app.state.runner = GraphRunner(graph)

        logger.info("LangGraph checkpointer initialized.")

        try:
            yield
        finally:
            logger.info("Application shutdown")
