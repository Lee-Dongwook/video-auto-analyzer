import json
from pathlib import Path

from pydantic import ValidationError

from app.domains.video.schemas import SceneVisualAnalysis
from app.infrastructure.vision.ollama import OllamaVisionProvider


class VisualAnalyzer:
    def __init__(self):
        self.provider = OllamaVisionProvider()

    def analyze(self, image_path: Path) -> SceneVisualAnalysis:
        prompt = """
        Analyze this video scene image.

        Identify:
        1. Main objects and entities visible in the image.
        2. Actions or activities that can be directly observed.
        3. The overall mood or atmosphere.
        4. Relevant content tags.

        Rules:
        - Describe only what is visually observable.
        - Do not invent events outside the image.
        - Do not assume an object's identity if uncertain.
        - Use concise English descriptions.
        - Return valid JSON with exactly these fields:

        {
            "description": "A concise scene description",
            "objects": ["object1", "object2"],
            "actions": ["action1"],
            "mood": ["mood1"],
            "tags": ["tag1", "tag2"]
        }
        """

        raw_response = self.provider.analyze_image(
            image_path=image_path,
            prompt=prompt,
        )

        try:
            data = json.loads(raw_response)
            return SceneVisualAnalysis.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as exc:
            raise ValueError(
                f"Failed to parse visual analysis result: {exc}"
            ) from exc
