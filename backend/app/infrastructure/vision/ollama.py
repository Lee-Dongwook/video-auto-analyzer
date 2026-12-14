from pathlib import Path

import ollama
from app.core.config import settings
from app.infrastructure.vision.base import BaseVisionProvider


class OllamaVisionProvider(BaseVisionProvider):
    def __init__(self):
        self.model = settings.vision_model
        self.client = ollama.Client(
            host=settings.ollama_base_url,
        )

    def analyze_image(self, image_path: Path, prompt: str):
        response = self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                    "images": [str(image_path)],
                }
            ],
            format="json",
            options={
                "temperature": 0.2,
                **({"num_ctx": settings.ollama_num_ctx} if settings.ollama_num_ctx else {}),
            },
            keep_alive=settings.ollama_keep_alive,
        )

        return response.message.content
