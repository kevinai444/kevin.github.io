import pytest
from src.errors import (
    LLMError,
    RateLimitError,
    AuthenticationError,
    InvalidRequestError,
    TimeoutError,
    APIError,
    ModelNotFoundError,
    normalize_error
)


class TestLLMError:
    def test_basic_error(self):
        error = LLMError("Test error")
        assert str(error) == "Test error"

    def test_error_with_details(self):
        error = LLMError(
            "Test error",
            status_code=500,
            provider="test_provider"
        )
        assert "Test error" in str(error)
        assert "test_provider" in str(error)
        assert "500" in str(error)


class TestNormalizeError:
    def test_normalize_401_error(self):
        error = Exception("Unauthorized")
        normalized = normalize_error(error, "test", status_code=401)
        assert isinstance(normalized, AuthenticationError)
        assert normalized.status_code == 401

    def test_normalize_429_error(self):
        error = Exception("Too many requests")
        normalized = normalize_error(error, "test", status_code=429)
        assert isinstance(normalized, RateLimitError)
        assert normalized.status_code == 429

    def test_normalize_404_error(self):
        error = Exception("Not found")
        normalized = normalize_error(error, "test", status_code=404)
        assert isinstance(normalized, ModelNotFoundError)
        assert normalized.status_code == 404

    def test_normalize_400_error(self):
        error = Exception("Bad request")
        normalized = normalize_error(error, "test", status_code=400)
        assert isinstance(normalized, InvalidRequestError)
        assert normalized.status_code == 400

    def test_normalize_500_error(self):
        error = Exception("Server error")
        normalized = normalize_error(error, "test", status_code=500)
        assert isinstance(normalized, APIError)
        assert normalized.status_code == 500

    def test_normalize_timeout_error(self):
        error = Exception("Request timeout occurred")
        normalized = normalize_error(error, "test")
        assert isinstance(normalized, TimeoutError)

    def test_normalize_generic_error(self):
        error = Exception("Some error")
        normalized = normalize_error(error, "test")
        assert isinstance(normalized, LLMError)
        assert normalized.provider == "test"
