from typing import Literal
from datetime import datetime

from pydantic import BaseModel, Field

AgentName = Literal[
    "video_analysis",
    "video_editing",
    "content",
    "publishing",
]

Intent = Literal[
    "analyze_video",
    "create_edit",
    "generate_content",
    "publish",
    "full_workflow",
    "unknown",
]

class ExecutionStepSchema(BaseModel):
    agent: AgentName
    action: str = Field(description="The action the agent should perform")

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

class ErrorResponse(BaseModel):
    code: str
    message: str
    request_id: str | None = None
    timestamp: datetime

