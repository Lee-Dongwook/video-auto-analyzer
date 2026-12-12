from typing import Any

from app.core.decision import (
    DecisionProvider,
    OllamaDecisionProvider,
)
from app.core.graph.dependencies import (
    DependencyExecutionError,
    validate_execution_plan,
)
from app.core.graph.router import route_to_next_agent
from app.core.state import AgentName, GraphState


class Supervisor:
    def __init__(
        self,
        decision_provider: DecisionProvider | None = None,
        available_agents: set[AgentName] | None = None,
    ) -> None:
        self.decision_provider = (
            decision_provider or OllamaDecisionProvider()
        )
        self.available_agents = available_agents
    
    def set_available_agents(
        self,
        agents: set[AgentName],
    ) -> None:
        self.available_agents = agents
    
    async def analyze_request_node(
        self,
        state: GraphState,
    ) -> dict[str, Any]:
        decision = await self.decision_provider.analyze(
            user_request=state.get("user_request", ""),
            source_video_ids=state.get("source_video_ids", []),
            project_id=state.get("project_id"),
            analysis_results=state.get("analysis_results", {}),
        )

        execution_plan = [
            {
                "agent": step.agent,
                "action": step.action,
                "status": "pending",
                "depends_on": step.depends_on,
                "input_refs": [],
                "output_refs": [],
            }
            for step in decision.execution_plan
        ]
        
        try:
            validate_execution_plan(
                execution_plan,
                available_agents=self.available_agents,
            )
        except DependencyExecutionError as exc:
            return {
                "execution_plan": execution_plan,
                "task_status": "failed",
                "next_agent": None,
                "errors": [
                    *state.get("errors", []),
                    {
                        "agent": "supervisor",
                        "error": str(exc),
                        "error_type": type(exc).__name__,
                    },
                ],
            }

        if decision.clarification_needed:
            return {
                "intent": decision.intent,
                "requirements": decision.requirements,
                "execution_plan": execution_plan,
                "requires_approval": False,
                "task_status": "waiting_for_input",
                "clarification_needed": True,
                "clarification_question": (
                    decision.clarification_question
                ),
                "next_agent": None,
            }
        
        if decision.requires_approval:
            return {
                "intent": decision.intent,
                "requirements": decision.requirements,
                "execution_plan": execution_plan,
                "requires_approval": True,
                "task_status": "waiting_for_approval",
                "clarification_needed": False,
                "clarification_question": None,
                "next_agent": None,
            }
        
        next_agent = route_to_next_agent(
            {"execution_plan": execution_plan}
        )

        return {
            "intent": decision.intent,
            "requirements": decision.requirements,
            "execution_plan": execution_plan,
            "requires_approval": False,
            "task_status": (
                "running" if next_agent else "completed"
            ),
            "clarification_needed": decision.clarification_needed,
            "clarification_question": decision.clarification_question,
            "next_agent": next_agent,
        }
    
    async def evaluate_execution_node(
        self,
        state: GraphState,
    ) -> dict[str, Any]:
        try:
            next_agent = route_to_next_agent(state)
        
        except Exception as exc:
            return {
                "task_status": "failed",
                "next_agent": None,
                "errors": [
                    *state.get("errors", []),
                    {
                        "stage": "supervisor_evaluation",
                        "error_type": type(exc).__name__,
                        "message": str(exc),
                    },
                ],
            }

        if next_agent is None:
            return {
                "task_status": "completed",
                "next_agent": None,
            }

        return {
            "task_status": "running",
            "next_agent": next_agent,
        }
    

    async def run_node(
        self,
        state: GraphState,
    ) -> dict[str, Any]:
        if not state.get("execution_plan"):
            return await self.analyze_request_node(state)
        
        return await self.evaluate_execution_node(state)

