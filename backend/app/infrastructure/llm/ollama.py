from langchain_ollama import ChatOllama
from langchain_core.language_models import BaseChatModel

from app.core.config import settings
from app.infrastructure.llm.base import BaseLLMProvider

class OllamaProvider(BaseLLMProvider):

    def __init__(
        self,
        model: str | None = None,
        base_url: str | None = None,
    ):
        self.model = model or settings.llm_model
        self.base_url = base_url or settings.ollama_base_url

    def get_chat_model(self) -> BaseChatModel:
        return ChatOllama(
            model=self.model,
            base_url=self.base_url,
            temperature=0.7,
        )
