
from typing import Any, Literal

from pydantic import BaseModel, Field


ExecutionStatus = Literal[
    "pending",
    "planning",
    "running",
    "waiting_for_input",
    "waiting_for_approval",
    "completed",
    "failed",
]


class ExecutionRequest(BaseModel):
    task_id: str | None = None
    user_id: str | None = None
    project_id: str | None = None
    user_request: str = Field(min_length=1)
    source_video_ids: list[str] = Field(default_factory=list)


class ExecutionResponse(BaseModel):
    thread_id: str
    task_id: str
    task_status: ExecutionStatus
    next_agent: str | None = None


class ExecutionStateResponse(BaseModel):
    thread_id: str
    task_id: str | None = None
    task_status: ExecutionStatus | None = None

    current_agent: str | None = None
    next_agent: str | None = None

    execution_plan: list[dict[str, Any]] = Field(
        default_factory=list
    )
    errors: list[dict[str, Any]] = Field(
        default_factory=list
    )

    requires_approval: bool = False
