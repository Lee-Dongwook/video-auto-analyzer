from app.domains.content.schemas import (
    TitleGenerationRequest,
    TitleGenerationResponse,
)
from app.infrastructure.llm.factory import get_chat_model


class ContentService:
    def __init__(self):
        self.model = get_chat_model()
    
    def generate_titles(
        self,
        request: TitleGenerationRequest,
    ) -> TitleGenerationResponse:

        prompt = f""" 
        You are an expert short-form video content strategist.
    
        Generate {request.count} engaging video titles.

        Video description:
        {request.video_description}

        Desired tone:
        {request.tone}

        Requirements:
        - Make each title engaging and concise.
        - Avoid repetitive expressions.
        - Return only the titles, one per line.
        """

        response = self.model.invoke(prompt)

        titles = [
            line.strip().lstrip("-0123456789. ")
            for line in response.content.splitlines()
            if line.strip()
        ]

        return TitleGenerationResponse(titles=titles[:request.count])
