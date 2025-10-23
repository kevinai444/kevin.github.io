import asyncio
import time
import pytest
from src.services.pubmed.rate_limiter import AsyncRateLimiter


@pytest.mark.asyncio
async def test_rate_limiter_basic():
    """Test basic rate limiter functionality."""
    limiter = AsyncRateLimiter(rate=5.0, burst=5)
    
    await limiter.acquire()
    
    stats = limiter.get_stats()
    assert stats.total_requests == 1
    assert stats.allowed_requests == 1


@pytest.mark.asyncio
async def test_rate_limiter_burst():
    """Test that burst allows immediate requests up to burst size."""
    limiter = AsyncRateLimiter(rate=5.0, burst=5)
    
    start = time.monotonic()
    for _ in range(5):
        await limiter.acquire()
    elapsed = time.monotonic() - start
    
    assert elapsed < 0.5
    
    stats = limiter.get_stats()
    assert stats.total_requests == 5
    assert stats.allowed_requests == 5


@pytest.mark.asyncio
async def test_rate_limiter_throttling():
    """Test that rate limiter throttles requests beyond burst."""
    limiter = AsyncRateLimiter(rate=10.0, burst=5)
    
    for _ in range(5):
        await limiter.acquire()
    
    start = time.monotonic()
    await limiter.acquire()
    elapsed = time.monotonic() - start
    
    assert elapsed >= 0.09
    
    stats = limiter.get_stats()
    assert stats.total_requests == 6
    assert stats.throttled_requests >= 1


@pytest.mark.asyncio
async def test_rate_limiter_strict_rate():
    """Test that rate limiter enforces strict rate limit."""
    rate = 3.0
    limiter = AsyncRateLimiter(rate=rate, burst=3)
    
    num_requests = 10
    start = time.monotonic()
    
    for _ in range(num_requests):
        await limiter.acquire()
    
    elapsed = time.monotonic() - start
    
    min_expected_time = (num_requests - limiter.burst) / rate
    assert elapsed >= min_expected_time * 0.9


@pytest.mark.asyncio
async def test_rate_limiter_try_acquire_success():
    """Test try_acquire when tokens are available."""
    limiter = AsyncRateLimiter(rate=5.0, burst=5)
    
    result = await limiter.try_acquire()
    assert result is True
    
    stats = limiter.get_stats()
    assert stats.allowed_requests == 1
    assert stats.throttled_requests == 0


@pytest.mark.asyncio
async def test_rate_limiter_try_acquire_fail():
    """Test try_acquire when tokens are not available."""
    limiter = AsyncRateLimiter(rate=5.0, burst=2)
    
    await limiter.acquire()
    await limiter.acquire()
    
    result = await limiter.try_acquire()
    assert result is False
    
    stats = limiter.get_stats()
    assert stats.allowed_requests == 2
    assert stats.throttled_requests == 1


@pytest.mark.asyncio
async def test_rate_limiter_reset():
    """Test rate limiter reset functionality."""
    limiter = AsyncRateLimiter(rate=5.0, burst=5)
    
    for _ in range(5):
        await limiter.acquire()
    
    await limiter.reset()
    
    start = time.monotonic()
    await limiter.acquire()
    elapsed = time.monotonic() - start
    
    assert elapsed < 0.1


@pytest.mark.asyncio
async def test_rate_limiter_concurrent_requests():
    """Test rate limiter with concurrent requests."""
    limiter = AsyncRateLimiter(rate=5.0, burst=5)
    
    async def make_request():
        await limiter.acquire()
        return True
    
    start = time.monotonic()
    results = await asyncio.gather(*[make_request() for _ in range(10)])
    elapsed = time.monotonic() - start
    
    assert len(results) == 10
    assert all(results)
    
    min_expected_time = (10 - limiter.burst) / limiter.rate
    assert elapsed >= min_expected_time * 0.9


@pytest.mark.asyncio
async def test_rate_limiter_context_manager():
    """Test rate limiter as context manager."""
    limiter = AsyncRateLimiter(rate=5.0, burst=5)
    
    async with limiter:
        pass
    
    stats = limiter.get_stats()
    assert stats.total_requests == 1
    assert stats.allowed_requests == 1


@pytest.mark.asyncio
async def test_rate_limiter_multiple_tokens():
    """Test acquiring multiple tokens at once."""
    limiter = AsyncRateLimiter(rate=10.0, burst=10)
    
    await limiter.acquire(tokens=5)
    
    stats = limiter.get_stats()
    assert stats.available_tokens <= 5


@pytest.mark.asyncio
async def test_rate_limiter_refill():
    """Test that tokens refill over time."""
    limiter = AsyncRateLimiter(rate=10.0, burst=5)
    
    for _ in range(5):
        await limiter.acquire()
    
    await asyncio.sleep(0.3)
    
    result = await limiter.try_acquire()
    assert result is True


@pytest.mark.asyncio
async def test_rate_limiter_stats():
    """Test rate limiter statistics."""
    limiter = AsyncRateLimiter(rate=5.0, burst=3)
    
    for _ in range(3):
        await limiter.acquire()
    
    await limiter.try_acquire()
    
    stats = limiter.get_stats()
    assert stats.total_requests == 4
    assert stats.allowed_requests == 3
    assert stats.throttled_requests == 1


@pytest.mark.asyncio
async def test_rate_limiter_three_per_second():
    """Test specific requirement: 3 requests per second."""
    limiter = AsyncRateLimiter(rate=3.0)
    
    num_requests = 9
    start = time.monotonic()
    
    for _ in range(num_requests):
        await limiter.acquire()
    
    elapsed = time.monotonic() - start
    
    min_expected = (num_requests - limiter.burst) / 3.0
    max_expected = min_expected + 0.5
    
    assert min_expected <= elapsed <= max_expected
