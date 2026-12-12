from typing import Annotated, Any, Literal, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

TaskStatus = Literal[
    "pending",
    "planning",
    "running",
    "waiting_for_input",
    "waiting_for_approval",
    "completed",
    "failed",
]

AgentStatus = Literal[
    "pending",
    "running",
    "completed",
    "failed",
    "skipped",
]

AgentName = Literal[
    "video_analysis",
    "video_editing",
    "discovery",
    "content",
    "timeline",
    "execution",
    "rendering",
    "quality",
    "publishing",
]

class ExecutionStep(TypedDict, total=False):
    agent: AgentName
    action: str
    status: AgentStatus
    depends_on: list[AgentName]
    input_refs: list[str]
    output_refs: list[str]

    retry_count: int
    error: str | None
    error_type: str | None

class GraphState(TypedDict, total=False):
    # Chat Messages
    messages: Annotated[list[AnyMessage], add_messages]

    # Identifiers
    thread_id: str
    task_id: str
    user_id: str
    project_id: str

    # User Request
    user_request: str
    intent: str
    requirements: dict[str, Any]

    # Source Assets
    source_video_ids: list[str]
    source_asset_ids: list[str]

    # Execution
    execution_plan: list[ExecutionStep]
    current_agent: AgentName
    next_agent: AgentName

    agent_results: list[dict[str, Any]]
    input_refs: list[str]

    # Analysis
    analysis_results: dict[str, str]

    # Creative Planning
    editing_plan: dict[str, Any]
    timeline_id: str

    # Generated Outputs
    generated_content: dict[str, Any]

    # Task Status
    task_status: TaskStatus
    requires_approval: bool
    clarification_needed: bool
    clarification_question: str | None

    # Agent Tracking
    completed_agents: list[AgentName]
    failed_agents: list[AgentName]

    # Error Tracking
    errors: list[dict[str, Any]]

