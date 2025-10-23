from .client import LLMClient
from .provider_client import ProviderLLMClient, create_client
from .config import ClientConfig, RetryConfig
from .errors import (
    LLMError,
    RateLimitError,
    AuthenticationError,
    InvalidRequestError,
    TimeoutError,
    APIError,
    ModelNotFoundError,
    QuotaExceededError,
    normalize_error,
)
from .retry import with_retry, should_retry, calculate_backoff_delay
from .streaming import StreamChunk, StreamAccumulator, collect_stream
from .batch import BatchResult, BatchCompletionHelper, batch_process, batch_process_async
from .templates import (
    PromptTemplate,
    ChatPromptTemplate,
    MessageBuilder,
    COMMON_TEMPLATES,
    create_chat_messages,
)
from .adapters import (
    ProviderAdapter,
    OpenRouterAdapter,
    GLMAdapter,
    GeminiAdapter,
    ClaudeAdapter,
)

__version__ = "0.1.0"

__all__ = [
    # Main clients
    "LLMClient",
    "ProviderLLMClient",
    "create_client",
    
    # Configuration
    "ClientConfig",
    "RetryConfig",
    
    # Errors
    "LLMError",
    "RateLimitError",
    "AuthenticationError",
    "InvalidRequestError",
    "TimeoutError",
    "APIError",
    "ModelNotFoundError",
    "QuotaExceededError",
    "normalize_error",
    
    # Retry
    "with_retry",
    "should_retry",
    "calculate_backoff_delay",
    
    # Streaming
    "StreamChunk",
    "StreamAccumulator",
    "collect_stream",
    
    # Batch processing
    "BatchResult",
    "BatchCompletionHelper",
    "batch_process",
    "batch_process_async",
    
    # Templates
    "PromptTemplate",
    "ChatPromptTemplate",
    "MessageBuilder",
    "COMMON_TEMPLATES",
    "create_chat_messages",
    
    # Adapters
    "ProviderAdapter",
    "OpenRouterAdapter",
    "GLMAdapter",
    "GeminiAdapter",
    "ClaudeAdapter",
]
