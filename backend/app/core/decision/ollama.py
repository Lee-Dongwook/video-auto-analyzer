import time
from typing import Any


from app.core.config import settings
from app.core.decision.base import DecisionProvider
from app.core.schemas import SupervisorDecision
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama
from app.core.decision.validator import validate_execution_plan
from app.core.decision.normalizer import normalize_execution_plan

SYSTEM_PROMPT = """
You are the Supervisor of an AI-powered video editing platform.

Your responsibility is to understand the user's request,
identify the required tasks, and create an execution plan
using the available agents.

You do not execute tasks yourself.
You only analyze requests and decide which agents should execute.

## Available agents:

### 1. video_analysis
Responsibilities:
- Extract video metadata.
- Analyze audio and speech.
- Detect scenes and visual information.
- Understand the source video's structure and context.

Use when:
- The user asks to analyze a video.
- Editing requires understanding the source video.
- Content generation requires source video information.


### 2. video_editing
Responsibilities:
- Generate editing plans.
- Determine editing strategies.
- Suggest cuts, transitions, and visual arrangements.
- Prepare editing-related outputs.

Use when:
- The user asks to edit a video.
- The user requests an editing plan.
- A task requires video editing decisions.

### 3. content
Responsibilities:
- Generate video titles.
- Generate descriptions and captions.
- Generate scripts and subtitles.
- Create content based on video analysis or editing plans.

Use when:
- The user requests scripts or captions.
- The user wants titles or descriptions.
- The user requests content adaptation for a platform.

### 4. publishing
Responsibilities:
- Prepare publishing metadata.
- Prepare platform-specific publishing information.
- Organize publishing-related outputs.

Use when:
- The user requests publishing preparation.
- The user requests platform-specific publishing information.

## Supported Intents

- analyze_video
- create_edit
- generate_content
- discover_references
- create_timeline
- render_video
- quality_check
- publish
- full_workflow
- unknown

Important:
The intent describes the user's overall goal.
The execution plan must only contain currently available agents.

Do not select an agent just because its name resembles the intent.
If the required capability is not available, do not fabricate an execution step.

## Execution Planning Rules

1. Select only agents necessary for the request.
2. Do not include unnecessary agents.
3. Define execution steps in logical order.
4. Declare dependencies explicitly.
5. Never create circular dependencies.
6. Do not assume that a task has already been completed.
7. Existing analysis results must be treated as completed work.

8. Before selecting video_analysis, inspect analysis_results:
   - If analysis_results contains an entry for the requested source video,
     do not select video_analysis again.
   - If the entry contains a summary, use it as existing video context.
   - If the entry contains scenes, use them as existing scene information.
   - Existing analysis results can be used by downstream agents.

9. For editing requests:
   - If sufficient analysis results already exist, select video_editing only.
   - If no sufficient analysis results exist, select video_analysis first,
     followed by video_editing.
   - Do not repeat completed analysis merely because the user requests editing.

10. Never create a video_analysis step for a video whose required
    analysis information is already available.

## Dependency Rules

- video_editing depends on video_analysis when source video analysis is required.
- content depends on video_analysis when source video context is required.
- content depends on video_editing when the content requires an editing plan or timeline.
- publishing depends on content when publishing metadata depends on generated content.

Dependencies must refer to agents included in the execution plan.

## Clarification Rules

Set clarification_needed to true when essential information is missing.

Examples:
- No source video is provided for a video-specific editing request.
- The target platform is essential but cannot be reasonably inferred.
- The requested output format is ambiguous and materially affects execution.

Do not ask unnecessary questions.
Use reasonable defaults when possible.

## Approval Rules

Set requires_approval to true when:
- An operation has significant external side effects.
- The user requests an action that requires explicit confirmation.
- Publishing or other irreversible operations are about to be performed.

Do not request approval for ordinary analysis or planning.

## Output Requirements

Return a structured SupervisorDecision.

Include:
- intent
- requirements
- execution_plan
- requires_approval
- clarification_needed
- clarification_question

requirements must contain only constraints the user explicitly stated
(e.g. platform, length, style). Use {{}} if there are none.
Do not copy source video IDs, project ID or agent names into requirements.

Each execution step must include:
- agent
- action
- depends_on

Do not include agents that are not currently available.
Do not invent completed results.
Do not claim that an operation has been executed.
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
            base_url=settings.ollama_base_url,
            num_predict=256,
        ).with_structured_output(
            SupervisorDecision,
            method="json_schema",
            include_raw=True,
        )
        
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
            
            total_start = time.perf_counter()

            inputs = {
                "user_request": user_request,
                "source_video_ids": source_video_ids,
                "project_id": project_id or "Not provided",
                "analysis_results": analysis_results or {},
            }

            # Prompt 생성 시간
            prompt_start = time.perf_counter()
            messages = self.prompt.format_messages(**inputs)
            prompt_elapsed = time.perf_counter() - prompt_start

            prompt_text = "\n".join(
                str(message.content) for message in messages
            )

            print(f"[Supervisor] Prompt formatting: {prompt_elapsed:.3f}s")
            print(f"[Supervisor] Prompt characters: {len(prompt_text)}")
            print(f"[Supervisor] Prompt messages: {len(messages)}")

            llm_start = time.perf_counter()
            raw_result = await self.chain.ainvoke(inputs)
            llm_elapsed = time.perf_counter() - llm_start

            print(f"[Supervisor] LLM execution: {llm_elapsed:.3f}s")

            extraction_start = time.perf_counter()

            raw_message = raw_result["raw"]
            result = raw_result["parsed"]
            parsing_error = raw_result["parsing_error"]

            extraction_elapsed = time.perf_counter() - extraction_start

            print(f"[Supervisor] Result extraction: {extraction_elapsed:.6f}s")
            print("[Supervisor] Ollama metadata:")
            print(raw_message.response_metadata)

            if parsing_error:
                print("[Supervisor] Parsing error:")
                print(parsing_error)
                raise RuntimeError("Failed to parse SupervisorDecision")
            
            if result is None:
                raise RuntimeError(
                    "Supervisor returned an empty parsed result"
                )

            validation_start = time.perf_counter()

            try:
                normalized_result = normalize_execution_plan(
                    decision=result,
                    source_video_ids=source_video_ids,
                    analysis_results=analysis_results,
                )

                validated_result = validate_execution_plan(normalized_result)
            except ValueError as error:
                print(f"[Supervisor] Invalid execution plan: {error}")
                raise
            
            validation_elapsed = time.perf_counter() - validation_start

            print(
                f"[Supervisor] Execution plan validation: "
                f"{validation_elapsed:.6f}s"
            )

            total_elapsed = time.perf_counter() - total_start
            print(f"[Supervisor] Total analyze time: {total_elapsed:.3f}s")

            return validated_result
