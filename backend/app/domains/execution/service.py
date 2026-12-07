
from typing import Any
from uuid import uuid4

from app.core.graph.runner import GraphRunner
from app.core.state import GraphState
from app.domains.execution.schemas import (
    ExecutionRequest,
    ExecutionResponse,
    ExecutionStateResponse,
)


class ExecutionService:
    def __init__(self, runner: GraphRunner):
        self.runner = runner

    async def start_execution(
        self,
        request: ExecutionRequest,
    ) -> ExecutionResponse:
        task_id = request.task_id or str(uuid4())

        initial_state: GraphState = {
            "task_id": task_id,
            "user_id": request.user_id or "",
            "project_id": request.project_id or "",
            "user_request": request.user_request,
            "source_video_ids": request.source_video_ids,
            "task_status": "pending",
            "requires_approval": False,
            "errors": [],
            "agent_results": [],
            "execution_plan": [],
        }

        result = await self.runner.run(initial_state)

        return ExecutionResponse(
            thread_id=result["thread_id"],
            task_id=task_id,
            task_status=result.get("task_status", "pending"),
            next_agent=result.get("next_agent"),
        )

    async def get_execution(
        self,
        thread_id: str,
    ) -> ExecutionStateResponse | None:
        snapshot = await self.runner.get_state(thread_id)

        if not snapshot.values:
            return None

        state: dict[str, Any] = snapshot.values

        return ExecutionStateResponse(
            thread_id=thread_id,
            task_id=state.get("task_id"),
            task_status=state.get("task_status"),
            current_agent=state.get("current_agent"),
            next_agent=state.get("next_agent"),
            execution_plan=state.get("execution_plan", []),
            errors=state.get("errors", []),
            requires_approval=state.get(
                "requires_approval",
                False,
            ),
        )
