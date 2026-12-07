
from abc import ABC, abstractmethod
from typing import Any

from app.core.state import AgentName, GraphState
from backend.app.core.tools import ToolContext, ToolResult


class BaseAgent(ABC):
    def __init__(self, name: AgentName, tool_context: ToolContext | None = None,) -> None:
        self.name = name
        self.tool_context = tool_context
    
    async def execute_tool(
        self,
        name: str,
        inputs: dict[str, Any],
    ) -> ToolResult:
        if self.tool_context is None:
            raise RuntimeError(
                f"ToolContext is not configured for agent: {self.name}"
            )
        
        return await self.tool_context.execute(name, inputs)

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
