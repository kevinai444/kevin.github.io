import pytest
from src import RetryConfig, should_retry, calculate_backoff_delay
from src.errors import RateLimitError, APIError, AuthenticationError, TimeoutError


class TestRetry:
    def test_should_retry_rate_limit(self):
        error = RateLimitError("Rate limit", status_code=429, provider="test")
        assert should_retry(error) is True

    def test_should_retry_api_error(self):
        error = APIError("Server error", status_code=500, provider="test")
        assert should_retry(error) is True

    def test_should_retry_timeout(self):
        error = TimeoutError("Timeout", provider="test")
        assert should_retry(error) is True

    def test_should_not_retry_auth_error(self):
        error = AuthenticationError("Auth failed", status_code=401, provider="test")
        assert should_retry(error) is False

    def test_calculate_backoff_delay(self):
        config = RetryConfig(
            initial_delay=1.0,
            exponential_base=2.0,
            max_delay=60.0,
            jitter=False
        )
        
        delay_0 = calculate_backoff_delay(0, config)
        delay_1 = calculate_backoff_delay(1, config)
        delay_5 = calculate_backoff_delay(5, config)
        
        assert delay_0 == 1.0
        assert delay_1 == 2.0
        assert delay_5 == 32.0

    def test_calculate_backoff_delay_with_max(self):
        config = RetryConfig(
            initial_delay=1.0,
            exponential_base=2.0,
            max_delay=10.0,
            jitter=False
        )
        
        delay_10 = calculate_backoff_delay(10, config)
        assert delay_10 == 10.0

    def test_calculate_backoff_delay_with_jitter(self):
        config = RetryConfig(
            initial_delay=1.0,
            exponential_base=2.0,
            max_delay=60.0,
            jitter=True
        )
        
        delay = calculate_backoff_delay(1, config)
        assert 1.0 <= delay <= 2.0
