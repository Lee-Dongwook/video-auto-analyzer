
from pathlib import Path

import pytest
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.graph import END, START, StateGraph

from app.core.graph.runner import GraphRunner
from app.core.state import GraphState


@pytest.mark.asyncio
async def test_graph_runner_saves_checkpoint(tmp_path: Path):
    db_path = tmp_path / "checkpoints.sqlite"

    async with AsyncSqliteSaver.from_conn_string(str(db_path)) as checkpointer:
        await checkpointer.setup()

        graph_builder = StateGraph(GraphState)

        def test_node(state: GraphState) -> dict:
            return {
                "task_status": "completed",
                "thread_id": state["thread_id"],
            }

        graph_builder.add_node("test", test_node)
        graph_builder.add_edge(START, "test")
        graph_builder.add_edge("test", END)

        graph = graph_builder.compile(checkpointer=checkpointer)
        runner = GraphRunner(graph)

        result = await runner.run({
            "task_id": "test-task",
            "user_request": "test request",
        })

        thread_id = result["thread_id"]

        assert result["task_status"] == "completed"
        assert await runner.has_checkpoint(thread_id) is True

        saved_state = await runner.get_state(thread_id)

        assert saved_state.values["task_id"] == "test-task"
        assert saved_state.values["task_status"] == "completed"
        assert saved_state.values["thread_id"] == thread_id
