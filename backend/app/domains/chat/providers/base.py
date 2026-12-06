from abc import ABC, abstractmethod
from typing import Any


class ChatProvider(ABC):
    @abstractmethod
    async def generate_response(
        self,
        user_message: str,
        execution_result: dict[str, Any],
    ) -> str:
        raise NotImplementedError
