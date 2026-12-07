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
]

AgentName = Literal[
    "video_analysis",
    "video_editing",
    "content",
    "publishing",
]

class ExecutionStep(TypedDict):
    agent: AgentName
    action: str
    status: AgentStatus
    depends_on: list[AgentName]
    input_refs: list[str]
    output_refs: list[str]

class GraphState(TypedDict, total=False):
    # Chat Messages
    messages: Annotated[list[AnyMessage], add_messages]

    thread_id: str
    task_id: str
    user_id: str
    project_id: str

    user_request: str
    intent: str
    requirements: dict[str, Any]

    source_video_ids: list[str]

    execution_plan: list[ExecutionStep]
    current_agent: str
    next_agent: str

    analysis_results: dict[str, str]

    editing_plan: dict[str, Any]
    timeline_id: str

    generated_content: dict[str, Any]

    task_status: TaskStatus
    requires_approval: bool
    errors: list[dict[str, Any]]

    clarification_needed: bool
    clarification_question: str | None

    agent_results: list[dict[str, Any]]
    input_refs: list[str]

    completed_agents: list[AgentName]
    failed_agents: list[AgentName]
