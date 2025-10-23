from typing import Optional, Any, Dict


class LLMError(Exception):
    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        provider: Optional[str] = None,
        original_error: Optional[Exception] = None,
        response_data: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.provider = provider
        self.original_error = original_error
        self.response_data = response_data

    def __str__(self):
        parts = [self.message]
        if self.provider:
            parts.append(f"Provider: {self.provider}")
        if self.status_code:
            parts.append(f"Status: {self.status_code}")
        return " | ".join(parts)


class RateLimitError(LLMError):
    pass


class AuthenticationError(LLMError):
    pass


class InvalidRequestError(LLMError):
    pass


class TimeoutError(LLMError):
    pass


class APIError(LLMError):
    pass


class ModelNotFoundError(LLMError):
    pass


class QuotaExceededError(LLMError):
    pass


def normalize_error(
    error: Exception,
    provider: str,
    status_code: Optional[int] = None,
    response_data: Optional[Dict[str, Any]] = None,
) -> LLMError:
    error_message = str(error)
    
    if status_code == 401 or status_code == 403:
        return AuthenticationError(
            message=f"Authentication failed: {error_message}",
            status_code=status_code,
            provider=provider,
            original_error=error,
            response_data=response_data,
        )
    
    if status_code == 429:
        return RateLimitError(
            message=f"Rate limit exceeded: {error_message}",
            status_code=status_code,
            provider=provider,
            original_error=error,
            response_data=response_data,
        )
    
    if status_code == 404:
        return ModelNotFoundError(
            message=f"Model or endpoint not found: {error_message}",
            status_code=status_code,
            provider=provider,
            original_error=error,
            response_data=response_data,
        )
    
    if status_code == 400:
        return InvalidRequestError(
            message=f"Invalid request: {error_message}",
            status_code=status_code,
            provider=provider,
            original_error=error,
            response_data=response_data,
        )
    
    if status_code and status_code >= 500:
        return APIError(
            message=f"API error: {error_message}",
            status_code=status_code,
            provider=provider,
            original_error=error,
            response_data=response_data,
        )
    
    if isinstance(error, TimeoutError) or "timeout" in error_message.lower():
        return TimeoutError(
            message=f"Request timeout: {error_message}",
            status_code=status_code,
            provider=provider,
            original_error=error,
            response_data=response_data,
        )
    
    return LLMError(
        message=error_message,
        status_code=status_code,
        provider=provider,
        original_error=error,
        response_data=response_data,
    )
