
from typing import Any

from app.core.tools.base import ToolResult
from app.core.tools.registry import ToolRegistry


class ToolContext:
    def __init__(
        self,
        registry: ToolRegistry,
        allowed_tools: list[str],
    ) -> None:
        self._registry = registry
        self._allowed_tools = frozenset(allowed_tools)

        unknown_tools = self._allowed_tools - set(registry.list_names())

        if unknown_tools:
            raise ValueError(
                f"Unknown tools configured: {sorted(unknown_tools)}"
            )
        
    @property
    def available_tools(self) -> list[str]:
        return sorted(self._allowed_tools)
        
    async def execute(
        self,
        name: str,
        inputs: dict[str, Any]
    ) -> ToolResult:
        if name not in self._allowed_tools:
            return ToolResult(
                success=False,
                error=f"Tool access denied: {name}"
            )

        tool = self._registry.get(name)
        return await tool.ainvoke(inputs)
        
    def get_tool_descriptions(self) -> list[dict[str,str]]:
        descriptions = []

        for name in sorted(self._allowed_tools):
            tool = self._registry.get(name)

            descriptions.append({
                "name": tool.name,
                "description": tool.description,
            })
            
        return descriptions
