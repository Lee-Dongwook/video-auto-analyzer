import json

from pydantic import ValidationError

from app.infrastructure.llm.factory import get_chat_model
from app.domains.video.schemas import VideoIntelligenceResponse


class VideoIntelligenceAnalyzer:

    def __init__(self):
        self.model = get_chat_model()
    
    def _build_prompt(self, video_context: dict) -> str:
        return f"""
        You are an expert multimodal video intelligence analyst.

Analyze the provided Unified Video Context.

Your task is to understand the video using temporal,
visual, and audio information together.

## Analysis Requirements

### 1. Temporal Understanding
- Understand events in chronological order.
- Identify meaningful changes between scenes.
- Use scene start and end timestamps when describing events.
- Do not assume that consecutive scenes are causally related.

### 2. Visual Understanding
- Analyze visual descriptions, objects, actions, and mood.
- Use semantic tags as supporting information.
- Do not invent visual details that are not provided.

### 3. Audio Understanding
- Analyze transcript segments and their timestamps.
- Identify the main message and meaningful statements.
- Distinguish spoken information from visual observations.
- Do not infer speech from visual context.

### 4. Cross-modal Correlation
- Compare visual and audio information when they overlap in time.
- Identify whether they appear consistent, complementary, or unrelated.
- Do not assume that a transcript describes the currently visible scene.
- Treat temporal overlap as evidence of co-occurrence, not proof of causation.

### 5. Key Event Detection
- Identify the most meaningful events.
- Preserve chronological order.
- Include timestamps when the available evidence supports them.
- Avoid repeating minor visual details as separate events.

### 6. Content Intelligence
- Identify the central topic.
- Analyze overall mood and likely target audience.
- Suggest content opportunities grounded in the available evidence.
- Recommend suitable content formats.

## Evidence Rules

- Base every conclusion only on the provided context.
- Distinguish directly observed information from interpretation.
- Missing visual or audio information must not be treated as evidence.
- Evidence references identify the source of information.
- Do not invent timestamps, dialogue, objects, or events.

## Output Requirements

Return Korean responses.

Return ONLY valid JSON using this structure:

{{
    "summary": "Overall video summary",
    "main_topic": "Main topic",
    "key_events": [],
    "overall_mood": [],
    "target_audience": [],
    "content_potential": [],
    "suggested_formats": []
}}

## Unified Video Context

{json.dumps(video_context, ensure_ascii=False, indent=2)}
    """

    def analyze(self, video_context: dict) -> dict:
        video_id = video_context.get("video_id")
        timeline = video_context.get("timeline")

        if not video_id:
            raise ValueError("video_context must contain video_id")

        if not isinstance(timeline, list) or not timeline:
            raise ValueError("video_context must contain a non-empty timeline")

        prompt = self._build_prompt(video_context)

        response = self.model.invoke(prompt)
        content = response.content

        if isinstance(content, list):
            content = "".join(
                item.get("text", "")
                for item in content
                if isinstance(item, dict)
            )
        if not isinstance(content, str):
            raise ValueError("LLM response content must be a string")
        
        content = content.strip()

        if content.startswith("```"):
            content = content.removeprefix("```json").removeprefix("```")
            content = content.removesuffix("```").strip()

        try:
            data = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "LLM returned an invalid JSON response"
            ) from exc

        try:
            result = VideoIntelligenceResponse(
                video_id=video_id,
                **data,
            )
        except ValidationError as exc:
            raise ValueError(
                "LLM response does not match VideoIntelligenceResponse"
            ) from exc

        return result.model_dump()
