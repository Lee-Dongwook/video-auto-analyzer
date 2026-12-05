
from abc import ABC, abstractmethod

from app.core.state import AgentName, GraphState


class BaseAgent(ABC):
    def __init__(self, name: AgentName) -> None:
        self.name = name

    @abstractmethod
    async def execute(
        self,
        state: GraphState,
    ) -> list[str]:
        """
        Execute the agent's task.

        Returns:
            References to generated outputs.
        """
        raise NotImplementedError
