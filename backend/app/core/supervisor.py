from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from app.core.schemas import SupervisorDecision
from app.core.state import GraphState

SYSTEM_PROMPT = """
You are the Supervisor of an AI-powered video editing platform.

Your responsibility is to understand the user's request and create
a structured execution plan.

Available agents:

1. video_analysis
   - Analyze video scenes, audio, transcripts, and visual content.
   - Reuse existing analysis results whenever possible.

2. video_editing
   - Select video segments.
   - Create editing plans and timelines.

3. content
   - Generate titles, descriptions, hashtags, and captions.

4. publishing
   - Prepare and publish content to supported platforms.

Rules:
- Select only agents necessary for the user's request.
- Keep execution steps in the correct order.
- Do not invent source video IDs.
- Do not include unnecessary agents.
- If essential information is missing, request clarification.
- Do not assume that rendering or publishing is approved.
- Return only structured output matching the provided schema.
"""

class Supervisor:
    def __init__(
        self,
        model: str = "qwen2.5:7b",
        temperature: float = 0,
    ) -> None:
        self.llm = ChatOllama(
            model=model,
            temperature=temperature,
        ).with_structured_output(SupervisorDecision)

        self.prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT),
                (
                    "human",
                    """
                    User request:
                    {user_request}

                    Source video IDs:
                    {source_video_ids}

                    Project ID:
                    {project_id}

                    Existing analysis results:
                    {analysis_results}
                    """,
                ),
            ]
        )

        self.chain = self.prompt | self.llm

    async def analyze_request(
        self,
        state: GraphState,
    ) -> SupervisorDecision:
        return await self.chain.ainvoke(
            {
                "user_request": state.get("user_request", ""),
                "source_video_ids": state.get("source_video_ids", []),
                "project_id": state.get("project_id", ""),
                "analysis_results": state.get("analysis_results", {}),
            }
        )
    
    async def analyze_request_node(
        self,
        state: GraphState,
    ) -> dict:
        decision = await self.analyze_request(state)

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
