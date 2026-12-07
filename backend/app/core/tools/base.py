import logging
from abc import ABC, abstractmethod
from time import perf_counter
from typing import Any, Type

from pydantic import BaseModel, ValidationError
from app.core.state import AgentName, GraphState
from app.core.tools.context import ToolContext
from app.core.tools.base import ToolResult

logger = logging.getLogger(__name__)

class ToolResult(BaseModel):
    success: bool
    data: Any = None
    error: str | None = None
    execution_time_ms: float = 0.0

class BaseTool(ABC):

    def __init__(
        self,
        name: AgentName,
        tool_context: ToolContext | None = None,
    ) -> None:
        self.name = name
        self.tool_context = tool_context

    @abstractmethod
    async def execute(self, state: GraphState) -> list[str]:
        """Execute the tool's business logic."""
        raise NotImplementedError
    
    async def execute_tool(
        self,
        name: str,
        inputs: dict,
    ) -> ToolResult:
        if self.tool_context is None:
            return ToolResult(
                success=False,
                error=f"Agent '{self.name}' has no ToolContext configured."
            )
        
        return await self.tool_context.execute(name, inputs)
    
    @property
    def available_tools(self) -> list[str]:
        if self.tool_context is None:
            return []
        
        return self.tool_context.available_tools
