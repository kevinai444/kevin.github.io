import asyncio
import time
import logging
from typing import Optional
from src.models.pubmed_models import RateLimiterStats

logger = logging.getLogger(__name__)


class AsyncRateLimiter:
    """
    Token bucket rate limiter enforcing strict rate limits with queueing.
    
    Default: 3 requests per second (PubMed E-utilities without API key limit).
    Uses token bucket algorithm for smooth rate limiting.
    """
    
    def __init__(self, rate: float = 3.0, burst: Optional[int] = None):
        """
        Initialize the rate limiter.
        
        Args:
            rate: Maximum requests per second (default: 3.0)
            burst: Maximum burst size (default: same as rate)
        """
        self.rate = rate
        self.burst = burst or int(rate)
        self.tokens = float(self.burst)
        self.last_update = time.monotonic()
        self.lock = asyncio.Lock()
        self.queue = asyncio.Queue()
        
        self._total_requests = 0
        self._allowed_requests = 0
        self._throttled_requests = 0
    
    async def _refill_tokens(self):
        """Refill tokens based on elapsed time."""
        now = time.monotonic()
        elapsed = now - self.last_update
        
        tokens_to_add = elapsed * self.rate
        self.tokens = min(self.burst, self.tokens + tokens_to_add)
        self.last_update = now
    
    async def acquire(self, tokens: int = 1) -> None:
        """
        Acquire tokens, blocking if necessary until tokens are available.
        
        Args:
            tokens: Number of tokens to acquire (default: 1)
        """
        self._total_requests += 1
        
        async with self.lock:
            await self._refill_tokens()
            
            while self.tokens < tokens:
                self._throttled_requests += 1
                
                wait_time = (tokens - self.tokens) / self.rate
                logger.debug(
                    f"Rate limit: waiting {wait_time:.3f}s "
                    f"(tokens: {self.tokens:.2f}/{self.burst})"
                )
                
                await asyncio.sleep(wait_time)
                await self._refill_tokens()
            
            self.tokens -= tokens
            self._allowed_requests += 1
            logger.debug(
                f"Rate limit: acquired {tokens} token(s) "
                f"(remaining: {self.tokens:.2f}/{self.burst})"
            )
    
    async def try_acquire(self, tokens: int = 1) -> bool:
        """
        Try to acquire tokens without blocking.
        
        Args:
            tokens: Number of tokens to acquire (default: 1)
            
        Returns:
            True if tokens were acquired, False otherwise
        """
        self._total_requests += 1
        
        async with self.lock:
            await self._refill_tokens()
            
            if self.tokens >= tokens:
                self.tokens -= tokens
                self._allowed_requests += 1
                return True
            else:
                self._throttled_requests += 1
                return False
    
    async def reset(self) -> None:
        """Reset the rate limiter to initial state."""
        async with self.lock:
            self.tokens = float(self.burst)
            self.last_update = time.monotonic()
    
    def get_stats(self) -> RateLimiterStats:
        """Get statistics about the rate limiter."""
        return RateLimiterStats(
            total_requests=self._total_requests,
            allowed_requests=self._allowed_requests,
            throttled_requests=self._throttled_requests,
            queue_size=self.queue.qsize(),
            available_tokens=self.tokens
        )
    
    async def __aenter__(self):
        """Context manager support."""
        await self.acquire()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager support."""
        return False
