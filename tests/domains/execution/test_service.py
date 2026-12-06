
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from app.domains.execution.schemas import ExecutionRequest
from app.domains.execution.service import ExecutionService


@pytest.mark.asyncio
async def test_start_execution():
    runner = SimpleNamespace(
        run=AsyncMock(
            return_value={
                "thread_id": "test-thread",
                "task_id": "test-task",
                "task_status": "completed",
                "next_agent": None,
            }
        )
    )

    service = ExecutionService(runner)

    result = await service.start_execution(
        ExecutionRequest(
            task_id="test-task",
            user_request="Analyze this video",
            source_video_ids=["video-123"],
        )
    )

    assert result.thread_id == "test-thread"
    assert result.task_id == "test-task"
    assert result.task_status == "completed"

    runner.run.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_execution():
    snapshot = SimpleNamespace(
        values={
            "task_id": "test-task",
            "task_status": "completed",
            "current_agent": "video_analysis",
            "next_agent": None,
            "execution_plan": [],
            "errors": [],
            "requires_approval": False,
        }
    )

    runner = SimpleNamespace(
        get_state=AsyncMock(return_value=snapshot)
    )

    service = ExecutionService(runner)

    result = await service.get_execution("test-thread")

    assert result is not None
    assert result.thread_id == "test-thread"
    assert result.task_id == "test-task"
    assert result.task_status == "completed"

    runner.get_state.assert_awaited_once_with("test-thread")


@pytest.mark.asyncio
async def test_get_execution_returns_none_when_checkpoint_missing():
    snapshot = SimpleNamespace(values={})

    runner = SimpleNamespace(
        get_state=AsyncMock(return_value=snapshot)
    )

    service = ExecutionService(runner)

    result = await service.get_execution("unknown-thread")

    assert result is None
