from typing import Any

from app.core.graph.builder import build_graph


class GraphRuntime:
    def __init__(
        self,
        checkpointer: Any | None = None,
    ) -> None:
        self.graph = build_graph(
            checkpointer=checkpointer,
        )

    async def execute(
        self,
        initial_state: dict[str, Any],
        thread_id: str,
    ) -> dict[str, Any]:
        config = {
            "configurable": {
                "thread_id": thread_id,
            }
        }

        return await self.graph.ainvoke(
            initial_state,
            config=config,
        )
