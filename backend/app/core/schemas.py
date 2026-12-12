from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field
from app.core.state import AgentName

Intent = Literal[
    "analyze_video",
    "create_edit",
    "generate_content",
    "discover_references",
    "create_timeline",
    "render_video",
    "quality_check",
    "publish",
    "full_workflow",
    "unknown",
]

class ExecutionStepSchema(BaseModel):
    agent: AgentName
    action: str = Field(description="The action the agent should perform")
    depends_on: list[AgentName] = Field(
        default_factory=list,
        description="Agents that must complete before this agent executes",
    )

class SupervisorDecision(BaseModel):
    intent: Intent = Field(
        description="The primary intent of the user's request"
    )
    requirements: dict = Field(
        default_factory=dict,
        description="Structured requirements extracted from the user request",
    )
    execution_plan: list[ExecutionStepSchema] = Field(
        default_factory=list,
        description="Ordered list of agent execution steps",
    )
    requires_approval: bool = Field(
        default=False,
        description="Whether user approval is required before proceeding",
    )
    clarification_needed: bool = Field(
        default=False,
        description="Whether additional information is required from the user",
    )
    clarification_question: str | None = Field(
        default=None,
        description="Question to ask when required information is missing",
    )

class AgentExecutionResult(BaseModel):
    agent: AgentName
    status: Literal[
        "completed",
        "failed",
    ]

    output_refs: list[str] = Field(
        default_factory=list,
        description="References to generated outputs",
    )

    error: str | None = Field(
        default=None,
        description="Error message when execution fails",
    )

    error_type: str | None = Field(
        default=None,
        description="Exception class name when execution fails",
    )

    started_at: datetime | None = Field(
        default=None,
        description="Agent execution start time",
    )

    completed_at: datetime | None = Field(
        default=None,
        description="Agent execution completion time",
    )

    duration_ms: float | None = Field(
        default=None,
        ge=0,
        description="Agent execution duration in milliseconds",
    )
    retry_count: int = Field(default=0, ge=0)

class ErrorResponse(BaseModel):
    code: str
    message: str
    request_id: str | None = None
    timestamp: datetime

