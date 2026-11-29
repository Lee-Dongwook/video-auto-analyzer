import json

from app.infrastructure.llm.factory import get_chat_model
from app.domains.video.schemas import VideoIntelligenceResponse


class VideoIntelligenceAnalyzer:

    def __init__(self):
        self.model = get_chat_model()

    def analyze(self, video_context: dict) -> dict:
        timeline = video_context["timeline"]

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

        data = json.loads(content)

        result = VideoIntelligenceResponse(
            video_id=video_context["video_id"],
            **data,
        )

        return result.model_dump()
