from typing import Any

from app.core.decision import (
    DecisionProvider,
    OllamaDecisionProvider,
)

from app.core.state import GraphState

class Supervisor:
    def __init__(
        self,
        decision_provider: DecisionProvider | None = None,
    ) -> None:
        self.decision_provider = (
            decision_provider or OllamaDecisionProvider()
        )
    
    async def analyze_request_node(
        self,
        state: GraphState,
    ) -> dict:
        decision = await self.decision_provider.analyze(
            user_request=state.get("user_request", ""),
            source_video_ids=state.get("source_video_ids", []),
            project_id=state.get("project_id"),
            analysis_results=state.get("analysis_results", {}),
        )

        return {
            "intent": decision.intent,
            "requirements": decision.requirements,
            "execution_plan": [
                {
                    "agent": step.agent,
                    "action": step.action,
                    "status": "pending",
                    "input_refs": [],
                    "output_refs": [],
                }
                for step in decision.execution_plan
            ],
            "requires_approval": decision.requires_approval,
            "task_status": (
                "waiting_for_approval"
                if decision.clarification_needed
                else "planning"
            ),
            "clarification_needed": decision.clarification_needed,
            "clarification_question": decision.clarification_question,
        }
