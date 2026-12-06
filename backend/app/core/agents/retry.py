import asyncio
import logging

from dataclasses import dataclass
from typing import Awaitable, Callable, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")

@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 3
    timeout_seconds: float = 300.0
    initial_backoff_seconds: float = 1.0
    max_backoff_seconds: float = 8.0

    def __post_init__(self) -> None:
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        
        if self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")

        if self.initial_backoff_seconds < 0:
            raise ValueError("initial_backoff_seconds cannot be negative")

        if self.max_backoff_seconds < self.initial_backoff_seconds:
            raise ValueError(
                "max_backoff_seconds must be greater than or equal "
                "to initial_backoff_seconds"
            )

DEFAULT_RETRYABLE_EXCEPTIONS = (
    TimeoutError,
    ConnectionError,
)

async def execute_with_retry(
    operation: Callable[[], Awaitable[T]],
    *,
    agent_name: str,
    policy: RetryPolicy | None = None,
    retry_on: tuple[type[Exception], ...] = DEFAULT_RETRYABLE_EXCEPTIONS,
) -> T:
    policy = policy or RetryPolicy()

    for attempt in range(1, policy.max_attempts + 1):
        try:
            return await asyncio.wait_for(
                operation(),
                timeout=policy.timeout_seconds,
            )
        except retry_on:
            if attempt >= policy.max_attempts:
                logger.exception(
                    "Agent execution exhausted retries: "
                    "agent=%s attempts=%s",
                    agent_name,
                    attempt,
                )
                raise

            delay = min(
                policy.initial_backoff_seconds * (2 ** (attempt -1)),
                policy.max_backoff_seconds,
            )

            logger.warning(
                "Agent execution will retry: "
                "agent=%s attempt=%s/%s delay=%.2fs",
                agent_name,
                attempt,
                policy.max_attempts,
                delay,
                exc_info=True,
            )

            await asyncio.sleep(delay)
    
    raise RuntimeError("Unreachable retry state")
