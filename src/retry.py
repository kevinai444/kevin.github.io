import time
import random
import functools
from typing import Callable, TypeVar, Any, Type, Tuple
from .config import RetryConfig
from .errors import LLMError, RateLimitError, APIError, TimeoutError


T = TypeVar('T')


def should_retry(error: Exception) -> bool:
    if isinstance(error, (RateLimitError, APIError, TimeoutError)):
        return True
    
    if isinstance(error, LLMError):
        if error.status_code and error.status_code >= 500:
            return True
        if error.status_code == 429:
            return True
    
    return False


def calculate_backoff_delay(
    attempt: int,
    config: RetryConfig,
) -> float:
    delay = min(
        config.initial_delay * (config.exponential_base ** attempt),
        config.max_delay
    )
    
    if config.jitter:
        delay = delay * (0.5 + random.random() * 0.5)
    
    return delay


def with_retry(
    retry_config: RetryConfig,
    retryable_exceptions: Tuple[Type[Exception], ...] = (RateLimitError, APIError, TimeoutError),
):
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            last_error = None
            
            for attempt in range(retry_config.max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_error = e
                    
                    if attempt >= retry_config.max_retries:
                        raise
                    
                    if not should_retry(e):
                        raise
                    
                    delay = calculate_backoff_delay(attempt, retry_config)
                    time.sleep(delay)
            
            if last_error:
                raise last_error
            
            raise RuntimeError("Unexpected state in retry logic")
        
        return wrapper
    
    return decorator


async def with_retry_async(
    retry_config: RetryConfig,
    retryable_exceptions: Tuple[Type[Exception], ...] = (RateLimitError, APIError, TimeoutError),
):
    import asyncio
    
    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> T:
            last_error = None
            
            for attempt in range(retry_config.max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_error = e
                    
                    if attempt >= retry_config.max_retries:
                        raise
                    
                    if not should_retry(e):
                        raise
                    
                    delay = calculate_backoff_delay(attempt, retry_config)
                    await asyncio.sleep(delay)
            
            if last_error:
                raise last_error
            
            raise RuntimeError("Unexpected state in retry logic")
        
        return wrapper
    
    return decorator
