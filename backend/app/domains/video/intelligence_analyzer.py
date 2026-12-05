import json

from pydantic import ValidationError

from app.infrastructure.llm.factory import get_chat_model
from app.domains.video.schemas import VideoIntelligenceResponse


class VideoIntelligenceAnalyzer:

    def __init__(self):
        self.model = get_chat_model()

    def analyze(self, video_context: dict) -> dict:
        video_id = video_context.get("video_id")
        timeline = video_context.get("timeline")

        if not video_id:
            raise ValueError("video_context must contain video_id")

        if not isinstance(timeline, list) or not timeline:
            raise ValueError("video_context must contain a non-empty timeline")

        prompt = f"""
You are an expert video content analyst.

Analyze the following video context.

Your job is to understand:
1. What the video is about.
2. What important events happen.
3. What emotions or moods are conveyed.
4. Who would enjoy watching this video.
5. What content opportunities exist.
6. Which content formats would suit this video.

Video Context:
{json.dumps(timeline, ensure_ascii=False, indent=2)}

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

Important:
- Base your analysis only on the provided information.
- Do not invent events or visual details.
- Distinguish observed facts from inferred interpretations.
- Return Korean responses.
"""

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
