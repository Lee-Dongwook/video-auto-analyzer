from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    thread_id: str | None = None
    message: str = Field(min_length=1)


class ChatMessageResponse(BaseModel):
    thread_id: str
    message: str
    task_status: Literal[
        "completed",
        "failed",
        "waiting_for_input",
        "waiting_for_approval",
        "running",
    ]
    agent_results: list[dict[str, Any]] = Field(
        default_factory=list
    )
