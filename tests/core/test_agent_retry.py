
import asyncio

import pytest

from app.core.agents.retry import RetryPolicy, execute_with_retry


@pytest.mark.asyncio
async def test_execute_with_retry_succeeds_after_transient_failure():
    attempts = 0

    async def operation():
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            raise ConnectionError("Temporary connection failure")

        return ["output-1"]

    result = await execute_with_retry(
        operation,
        agent_name="video_analysis",
        policy=RetryPolicy(
            max_attempts=3,
            initial_backoff_seconds=0,
            max_backoff_seconds=0,
        ),
    )

    assert result == ["output-1"]
    assert attempts == 2


@pytest.mark.asyncio
async def test_execute_with_retry_raises_after_max_attempts():
    attempts = 0

    async def operation():
        nonlocal attempts
        attempts += 1
        raise ConnectionError("Connection unavailable")

    with pytest.raises(ConnectionError):
        await execute_with_retry(
            operation,
            agent_name="video_analysis",
            policy=RetryPolicy(
                max_attempts=3,
                initial_backoff_seconds=0,
                max_backoff_seconds=0,
            ),
        )

    assert attempts == 3


@pytest.mark.asyncio
async def test_execute_with_retry_retries_on_timeout():
    attempts = 0

    async def operation():
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            await asyncio.sleep(0.1)

        return ["output-1"]

    result = await execute_with_retry(
        operation,
        agent_name="video_analysis",
        policy=RetryPolicy(
            max_attempts=2,
            timeout_seconds=0.01,
            initial_backoff_seconds=0,
            max_backoff_seconds=0,
        ),
    )

    assert result == ["output-1"]
    assert attempts == 2


@pytest.mark.asyncio
async def test_execute_with_retry_does_not_retry_non_retryable_exception():
    attempts = 0

    async def operation():
        nonlocal attempts
        attempts += 1
        raise ValueError("Invalid agent input")

    with pytest.raises(ValueError, match="Invalid agent input"):
        await execute_with_retry(
            operation,
            agent_name="video_analysis",
            policy=RetryPolicy(
                max_attempts=3,
                initial_backoff_seconds=0,
                max_backoff_seconds=0,
            ),
        )

    assert attempts == 1


@pytest.mark.asyncio
async def test_execute_with_retry_propagates_cancellation():
    attempts = 0
    started = asyncio.Event()

    async def operation():
        nonlocal attempts
        attempts += 1
        started.set()
        await asyncio.Event().wait()

    task = asyncio.create_task(
        execute_with_retry(
            operation,
            agent_name="video_analysis",
        )
    )

    await started.wait()
    task.cancel()

    with pytest.raises(asyncio.CancelledError):
        await task

    assert attempts == 1


@pytest.mark.parametrize(
    "kwargs",
    [
        {"max_attempts": 0},
        {"timeout_seconds": 0},
        {"timeout_seconds": -1},
        {"initial_backoff_seconds": -1},
        {
            "initial_backoff_seconds": 5,
            "max_backoff_seconds": 2,
        },
    ],
)
def test_retry_policy_rejects_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        RetryPolicy(**kwargs)
