from abc import ABC, abstractmethod
from typing import Any

from langchain_core.language_models import BaseChatModel

class BaseLLMProvider(ABC):

    @abstractmethod
    def get_chat_model(self) -> BaseChatModel:
        """Return configured chat model."""
        raise NotImplementedError
    
    
