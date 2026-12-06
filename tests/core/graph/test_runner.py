
from pathlib import Path

import pytest
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt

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

@pytest.mark.asyncio
async def test_graph_runner_resumes_interrupted_execution(
    tmp_path: Path,
):
    db_path = tmp_path / "resume.sqlite"

    async with AsyncSqliteSaver.from_conn_string(str(db_path)) as checkpointer:
        await checkpointer.setup()

        graph_builder = StateGraph(GraphState)

        def approval_node(state: GraphState) -> dict:
            approval = interrupt({
                "message": "Approve this execution?",
                "task_id": state["task_id"],
            })

            return {
                "task_status": (
                    "completed" if approval == "approved" else "failed"
                ),
            }

        graph_builder.add_node("approval", approval_node)
        graph_builder.add_edge(START, "approval")
        graph_builder.add_edge("approval", END)

        graph = graph_builder.compile(checkpointer=checkpointer)
        runner = GraphRunner(graph)

        initial_result = await runner.run({
            "task_id": "resume-test-task",
            "user_request": "test approval",
        })

        thread_id = initial_result["thread_id"]

        interrupted_state = await runner.get_state(thread_id)

        assert interrupted_state.next == ("approval",)
        assert interrupted_state.tasks[0].interrupts

        resumed_result = await runner.resume(
            thread_id=thread_id,
            resume_value="approved",
        )

        assert resumed_result["task_status"] == "completed"

        final_state = await runner.get_state(thread_id)

        assert final_state.next == ()
        assert final_state.values["task_status"] == "completed"


@pytest.mark.asyncio
async def test_graph_runner_restores_checkpoint_after_reconnection(
    tmp_path: Path,
):
    db_path = tmp_path / "restore.sqlite"
    thread_id = "persistent-thread"

    graph_builder = StateGraph(GraphState)

    def test_node(state: GraphState) -> dict:
        return {
            "task_status": "completed",
            "thread_id": state["thread_id"],
        }

    graph_builder.add_node("test", test_node)
    graph_builder.add_edge(START, "test")
    graph_builder.add_edge("test", END)

    async with AsyncSqliteSaver.from_conn_string(str(db_path)) as checkpointer:
        await checkpointer.setup()

        graph = graph_builder.compile(checkpointer=checkpointer)
        runner = GraphRunner(graph)

        await runner.run({
            "thread_id": thread_id,
            "task_id": "persistent-task",
            "user_request": "persistent test",
        })

    # Simulate a new application lifecycle and SQLite connection.
    async with AsyncSqliteSaver.from_conn_string(str(db_path)) as checkpointer:
        await checkpointer.setup()

        graph = graph_builder.compile(checkpointer=checkpointer)
        runner = GraphRunner(graph)

        restored_state = await runner.get_state(thread_id)

        assert restored_state.values["task_id"] == "persistent-task"
        assert restored_state.values["task_status"] == "completed"
        assert restored_state.values["thread_id"] == thread_id
