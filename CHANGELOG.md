# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2024-10-23

### Added
- Initial release of provider-agnostic LLM client library
- Base `LLMClient` with OpenAI-compatible interface
- Configuration system with `ClientConfig` and `RetryConfig`
- Retry logic with exponential backoff and jitter
- Error normalization across providers
- Streaming support with Server-Sent Events (SSE) parsing
- Batch processing utilities with concurrent execution
- Prompt templating system with variable substitution
- Provider adapters:
  - OpenAI (direct API)
  - OpenRouter (multi-provider routing)
  - GLM (Zhipu AI ChatGLM)
  - Gemini (Google)
  - Claude (Anthropic)
- Comprehensive test suite (66 tests)
- Usage examples and documentation
- Context manager support for resource cleanup
- Timeout handling
- Custom error classes hierarchy:
  - `LLMError` (base)
  - `RateLimitError`
  - `AuthenticationError`
  - `InvalidRequestError`
  - `TimeoutError`
  - `APIError`
  - `ModelNotFoundError`
  - `QuotaExceededError`

### Features
- **Configurable Base URL**: Support for custom API endpoints
- **Model Selection**: Easy model configuration per request
- **API Key Management**: Secure API key handling
- **Headers Customization**: Custom headers for requests
- **Temperature & Max Tokens**: Generation parameter control
- **Streaming Chunks**: Real-time response streaming
- **Batch Helper**: Convenient batch processing wrapper
- **Message Builder**: Fluent API for building chat messages
- **Template Variables**: Dynamic prompt construction
- **Async Support**: Async batch processing utilities

### Technical Details
- Python 3.8+ compatibility
- Type hints throughout the codebase
- Minimal dependencies (requests library)
- Extensible adapter pattern for new providers
- Thread-safe batch processing
- Automatic retry on transient failures
- SSE stream parsing for real-time responses
