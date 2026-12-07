import logging
from abc import ABC, abstractmethod
from time import perf_counter
from typing import Any, Type

from pydantic import BaseModel, ValidationError

logger = logging.getLogger(__name__)

class ToolResult(BaseModel):
    success: bool
    data: Any = None
    error: str | None = None
    execution_time_ms: float = 0.0

class BaseTool(ABC):
    name: str
    description: str
    args_schema: Type[BaseModel]

    @abstractmethod
    async def execute(self, **kwargs: Any) -> Any:
        """Execute the tool's business logic."""
        raise NotImplementedError
    
    async def ainvoke(self, inputs: dict[str, Any]) -> ToolResult:
        start_time = perf_counter()

        try:
            validated = self.args_schema.model_validate(inputs)
            result = await self.execute(**validated.model_dump())

            return ToolResult(
                success=True,
                data=result,
                execution_time_ms=round(
                    (perf_counter() - start_time) * 1000, 2
                ),
            )
        except ValidationError as exc:
            return ToolResult(
                success=False,
                error=f"Invalid tool input: {exc}",
                execution_time_ms=round(
                    (perf_counter() - start_time) * 1000, 2
                ),
            )
        
        except Exception as exc:
            logger.exception("Tool execution failed: %s", self.name)

            return ToolResult(
                success=False,
                error=str(exc),
                execution_time_ms=round(
                    (perf_counter() - start_time) * 1000, 2
                ),
            )

