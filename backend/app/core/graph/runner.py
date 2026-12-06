
from typing import Any
from uuid import uuid4

from langgraph.types import Command

from app.core.state import GraphState

class GraphRunner:
    def __init__(self, graph: Any):
        self.graph = graph

    async def run(self, state: GraphState) -> GraphState:
        thread_id = state.get("thread_id") or str(uuid4())

        initial_state: GraphState = {
            **state,
            "thread_id": thread_id,
        }

        config = {
            "configurable": {
                "thread_id": thread_id,
            }
        }

        return await self.graph.ainvoke(
            initial_state,
            config=config,
        )
    
    async def get_state(self, thread_id: str):
        config = {
            "configurable": {
                "thread_id": thread_id,
            }
        }

        return await self.graph.aget_state(config)

    async def has_checkpoint(self, thread_id: str) -> bool:
        state = await self.get_state(thread_id)
        return state.values != {}
    
    async def resume(self, thread_id: str, resume_value: Any) -> GraphState:
        config = {
            "configurable": {
                "thread_id": thread_id,
            }
        }

        return await self.graph.ainvoke(
            Command(resume=resume_value),
            config=config,
        )
