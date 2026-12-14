from app.core.config import settings
from app.infrastructure.llm.base import BaseLLMProvider
from langchain_core.language_models import BaseChatModel
from langchain_ollama import ChatOllama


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
            keep_alive=settings.ollama_keep_alive,
            num_ctx=settings.ollama_num_ctx,
        )
