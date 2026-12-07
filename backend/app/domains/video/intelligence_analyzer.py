import json

from pydantic import ValidationError

from app.infrastructure.llm.factory import get_chat_model
from app.domains.video.schemas import VideoIntelligenceResponse


class VideoIntelligenceAnalyzer:

    def __init__(self):
        self.model = get_chat_model()
    
    def _build_prompt(self, video_context: dict) -> str:
        output_schema = """
    {
        "summary": "Overall video summary",
        "main_topic": "Main topic",
        "key_events": [],
        "temporal_events": [
            {
                "title": "Event title",
                "description": "Event description",
                "start_seconds": 2.0,
                "end_seconds": 5.0,
                "event_type": "visual",
                "importance": 4,
                "evidence_refs": [
                    {
                        "source": "visual_analysis",
                        "locator": "scene:1"
                    }
                ]
            }
        ],
        "overall_mood": [],
        "target_audience": [],
        "content_potential": [],
        "suggested_formats": []
    }
    """

        context_json = json.dumps(
            video_context,
            ensure_ascii=False,
            indent=2,
        )

        return f"""
    You are an expert multimodal video intelligence analyst.

    Analyze the provided Unified Video Context.

    ## Analysis Requirements

### 1. Temporal Understanding
- Understand events in chronological order.
- Identify meaningful changes between scenes.
- Use scene timestamps when describing events.
- Do not assume consecutive scenes are causally related.

### 2. Visual Understanding
- Analyze visual descriptions, objects, actions, mood, and tags.
- Do not invent visual details.

### 3. Audio Understanding
- Analyze transcript segments and timestamps.
- Distinguish spoken information from visual observations.
- Do not infer speech from visual context.

### 4. Cross-modal Correlation
- Compare visual and audio information when they overlap.
- Temporal overlap does not prove causation.

### 5. Key Event Detection
- Identify meaningful events.
- Preserve chronological order.
- Avoid repeating minor details as separate events.

### 6. Content Intelligence
- Identify the central topic.
- Analyze overall mood and likely target audience.
- Suggest content opportunities grounded in evidence.

## Temporal Event Requirements

- Every event must have valid start and end timestamps.
- Event timestamps must be within video duration.
- Use evidence_refs to identify supporting information.
- event_type must be visual, audio, or multimodal.
- importance must be an integer from 1 to 5.
- Do not create events without supporting evidence.
- key_events should summarize important temporal_events.
- Return an empty temporal_events array if no meaningful events exist.

## Evidence Rules

- Use only the provided context.
- Do not invent timestamps, dialogue, objects, or events.
- Missing modality information must not be treated as evidence.

## Output Requirements

Return Korean responses.
Return ONLY valid JSON matching this schema:

{output_schema}

## Unified Video Context

{context_json}
"""

    def _validate_temporal_events(
        self,
        result: VideoIntelligenceResponse,
        video_context: dict,
    ) -> None:
        duration_seconds = video_context.get("duration_seconds")
        timeline = video_context.get("timeline", [])

        if not isinstance(duration_seconds, (int, float)):
            raise ValueError(
                "video_context must contain duration_seconds"
            )

        valid_evidence_refs = set()

        for segment in timeline:
            for evidence in segment.get("evidence_refs", []):
                valid_evidence_refs.add(
                    (evidence["source"], evidence["locator"])
                )
        
        for event in result.temporal_events:
            if event.end_seconds > duration_seconds:
                raise ValueError(
                    f"Temporal event exceeds video duration: {event.title}"
                )
            overlaps_timeline = any(
                event.start_seconds < segment["end_seconds"]
                and event.end_seconds > segment["start_seconds"]
                for segment in timeline
            )

            if not overlaps_timeline:
                raise ValueError(
                    f"Temporal event does not overlap timeline: {event.title}"
                )

            if not event.evidence_refs:
                raise ValueError(
                    f"Temporal event has no evidence references: {event.title}"
                )
            
            for evidence in event.evidence_refs:
                reference = (evidence.source, evidence.locator)

                if reference not in valid_evidence_refs:
                    raise ValueError(
                        f"Invalid evidence reference in event: {event.title}"
                    )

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
        
        self._validate_temporal_events(
            result=result,
            video_context=video_context,
        )

        return result.model_dump()
