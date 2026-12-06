from typing import Any

from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

from app.core.decision.base import DecisionProvider
from app.core.schemas import SupervisorDecision

SYSTEM_PROMPT = """
You are the Supervisor of an AI-powered video editing platform.

Your responsibility is to understand the user's request and determine
which agents should execute the task.

Available agents:

1. video_analysis
   - Analyze source videos
   - Extract scenes, audio, transcripts, and visual information

2. video_editing
   - Create editing plans
   - Select and arrange video segments
   - Generate timeline editing instructions

3. content
   - Generate titles, descriptions, captions, and hashtags

4. publishing
   - Prepare and publish content to external platforms

Available intents:

- analyze_video
- create_edit
- generate_content
- publish
- full_workflow
- unknown

Rules:

- Create an execution plan in the correct execution order.
- Only include agents necessary for the requested task.
- Do not execute tasks yourself. Only create a decision.
- If essential information is missing, set clarification_needed to true.
- If the task requires user approval before proceeding,
  set requires_approval to true.
- Never assume that a video has already been analyzed unless
  analysis results are provided.

Dependency rules:

- Every execution step must define its dependencies.
- video_editing must depend on video_analysis when video_analysis
  is included in the execution plan.
- content must depend on video_analysis when it requires
  source video analysis results.
- content must depend on video_editing when it requires
  the generated editing plan or timeline.
- publishing must depend on content when content is included.
- Never include dependencies that are not present in the execution plan.
- Avoid circular dependencies.
- If an agent has no prerequisites, use an empty depends_on list.
- Do not include agents that are unnecessary for the user's request.
"""

class OllamaDecisionProvider(DecisionProvider):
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
        
    async def analyze(
        self,
        user_request: str,
        source_video_ids: list[str],
        project_id: str | None = None,
        analysis_results: dict[str, Any] | None = None,
        ) -> SupervisorDecision:
            return await self.chain.ainvoke(
            {
                "user_request": user_request,
                "source_video_ids": source_video_ids,
                "project_id": project_id or "Not provided",
                "analysis_results": analysis_results or {},
            }
        )
