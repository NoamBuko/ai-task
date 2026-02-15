import asyncio
import functools
from typing import Callable

from observability.logger import get_logger

log = get_logger(__name__)


def with_retry(max_attempts: int = 3, backoff_factor: float = 1.5):
    """Retry decorator with exponential backoff for Playwright operations."""

    def decorator(func: Callable):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except (TimeoutError, Exception) as e:
                    last_error = e
                    if attempt < max_attempts:
                        wait = backoff_factor ** (attempt - 1)
                        log.warning(
                            "retry_attempt",
                            func=func.__name__,
                            attempt=attempt,
                            wait_seconds=wait,
                            error=str(e),
                        )
                        await asyncio.sleep(wait)
                    else:
                        log.error(
                            "retry_exhausted",
                            func=func.__name__,
                            attempts=max_attempts,
                            error=str(e),
                        )
            raise last_error

        return wrapper

    return decorator
