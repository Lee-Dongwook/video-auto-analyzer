from abc import ABC, abstractmethod

from app.core.schemas import SupervisorDecision


class DecisionProvider(ABC):
    @abstractmethod
    async def analyze(
        self,
        user_request: str,
        source_video_ids: list[str],
        project_id: str | None = None,
        analysis_results: dict | None = None,
    ) -> SupervisorDecision:
        """Analyze a user request and return a structured decision."""
        raise NotImplementedError
