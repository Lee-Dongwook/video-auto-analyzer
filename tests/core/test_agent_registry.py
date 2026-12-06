
import pytest

from app.core.agents.base import BaseAgent
from app.core.agents.retry import RetryPolicy, execute_with_retry
from app.core.agents import registry
from app.core.state import GraphState


class FakeAgent(BaseAgent):
    def __init__(self, execute_fn):
        super().__init__("video_analysis")
        self.execute_fn = execute_fn

    async def execute(self, state: GraphState) -> list[str]:
        return await self.execute_fn(state)



@pytest.fixture
def fast_retry(monkeypatch):
    """Use the real retry implementation without waiting for backoff."""

    async def execute_with_fast_retry(
        operation,
        *,
        agent_name,
        policy=None,
        retry_on=None,
    ):
        kwargs = {
            "agent_name": agent_name,
            "policy": RetryPolicy(
                max_attempts=3,
                timeout_seconds=1,
                initial_backoff_seconds=0,
                max_backoff_seconds=0,
            ),
        }

        if retry_on is not None:
            kwargs["retry_on"] = retry_on

        return await execute_with_retry(operation, **kwargs)

    monkeypatch.setattr(
        registry,
        "execute_with_retry",
        execute_with_fast_retry,
    )


def make_state() -> GraphState:
    return {
        "execution_plan": [
            {
                "agent": "video_analysis",
                "action": "analyze_video",
                "status": "pending",
                "depends_on": [],
                "input_refs": [],
                "output_refs": [],
            }
        ],
        "agent_results": [],
        "task_status": "running",
    }


@pytest.mark.asyncio
async def test_agent_node_records_failure_after_max_attempts(fast_retry):
    attempts = 0

    async def execute_fn(state):
        nonlocal attempts
        attempts += 1
        raise ConnectionError("Connection unavailable")

    agent = FakeAgent(execute_fn)
    node = registry.create_agent_node(agent)

    result = await node(make_state())

    assert attempts == 3

    step = result["execution_plan"][0]
    assert step["status"] == "failed"
    assert step["output_refs"] == []

    agent_result = result["agent_results"][0]
    assert agent_result["agent"] == "video_analysis"
    assert agent_result["status"] == "failed"
    assert agent_result["error"] == "Connection unavailable"
    assert agent_result["error_type"] == "ConnectionError"

    assert result["task_status"] == "failed"


@pytest.mark.asyncio
async def test_agent_node_does_not_retry_non_retryable_exception(fast_retry):
    attempts = 0

    async def execute_fn(state):
        nonlocal attempts
        attempts += 1
        raise ValueError("Invalid agent input")

    agent = FakeAgent(execute_fn)
    node = registry.create_agent_node(agent)

    result = await node(make_state())

    assert attempts == 1

    step = result["execution_plan"][0]
    assert step["status"] == "failed"

    agent_result = result["agent_results"][0]
    assert agent_result["status"] == "failed"
    assert agent_result["error"] == "Invalid agent input"
    assert agent_result["error_type"] == "ValueError"

    assert result["task_status"] == "failed"
