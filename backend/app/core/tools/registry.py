
from typing import Iterable

from app.core.tools.base import BaseTool


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, BaseTool] = {}
    
    def register(self, tool: BaseTool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Tool already registered: {tool.name}")

        if not tool.name.strip():
            raise ValueError("Tool name cannot be empty.")
        
        self._tools[tool.name] = tool
    
    def register_many(self, tools: Iterable[BaseTool]) -> None:
        for tool in tools:
            self.register(tool)

    def get(self, name: str) -> BaseTool:
        tool = self._tools.get(name)

        if tool is None:
            raise KeyError(f"Tool not found: {name}")
        
        return tool
    
    def get_many(self, names: list[str]) -> list[BaseTool]:
        return [self.get(name) for name in names]
    
    def list_tools(self) -> list[BaseTool]:
        return list(self._tools.values())

    def list_names(self) -> list[str]:
        return list(self._tools.keys())
    
    def unregister(self, name:str) -> None:
        if name not in self._tools:
            raise KeyError(f"Tool not found: {name}")
        
        del self._tools[name]
    
    def __contains__(self, name:str) -> bool:
        return name in self._tools
    
    def __len__(self) -> int:
        return len(self._tools)
