from app.core.config import settings
from app.infrastructure.llm.base import BaseLLMProvider
from app.infrastructure.llm.ollama import OllamaProvider


def get_llm_provider() -> BaseLLMProvider:
    provider = settings.llm_provider.lower()

    if provider == "ollama":
        return OllamaProvider()
    
    raise ValueError(f"Unsupported LLM provider: {provider}")

def get_chat_model():
    return get_llm_provider().get_chat_model()
