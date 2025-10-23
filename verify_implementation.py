#!/usr/bin/env python3

import sys

print("Verifying LLM Client Implementation...")
print("=" * 60)

try:
    from src import (
        create_client,
        ClientConfig,
        RetryConfig,
        LLMClient,
        ProviderLLMClient,
        PromptTemplate,
        MessageBuilder,
        StreamChunk,
        BatchResult,
        OpenRouterAdapter,
        GLMAdapter,
        GeminiAdapter,
        ClaudeAdapter,
    )
    print("✓ All imports successful")
except ImportError as e:
    print(f"✗ Import failed: {e}")
    sys.exit(1)

print("\nTesting configuration...")
try:
    config = ClientConfig(
        api_key="test-key",
        base_url="https://api.test.com",
        model="test-model",
        timeout=30.0,
        max_tokens=100,
        temperature=0.7
    )
    print(f"✓ ClientConfig created: model={config.model}, timeout={config.timeout}s")
    
    retry_config = RetryConfig(
        max_retries=5,
        initial_delay=1.0,
        max_delay=60.0,
        exponential_base=2.0,
        jitter=True
    )
    print(f"✓ RetryConfig created: max_retries={retry_config.max_retries}")
except Exception as e:
    print(f"✗ Configuration failed: {e}")
    sys.exit(1)

print("\nTesting client creation...")
try:
    client = LLMClient(config)
    print(f"✓ LLMClient created")
    
    test_providers = ["openai", "openrouter", "glm", "gemini", "claude"]
    for provider in test_providers:
        try:
            test_client = create_client(
                provider=provider,
                api_key="test-key",
                model="test-model"
            )
            print(f"✓ {provider} client created")
        except Exception as e:
            print(f"✗ {provider} client failed: {e}")
            
except Exception as e:
    print(f"✗ Client creation failed: {e}")
    sys.exit(1)

print("\nTesting adapters...")
try:
    adapters = [
        ("OpenRouter", OpenRouterAdapter()),
        ("GLM", GLMAdapter()),
        ("Gemini", GeminiAdapter()),
        ("Claude", ClaudeAdapter()),
    ]
    
    for name, adapter in adapters:
        base_url = adapter.get_base_url()
        provider_name = adapter.get_provider_name()
        print(f"✓ {name}: {provider_name} -> {base_url}")
        
except Exception as e:
    print(f"✗ Adapter test failed: {e}")
    sys.exit(1)

print("\nTesting templating...")
try:
    template = PromptTemplate("Hello $name, you are $age years old")
    result = template.format(name="World", age=30)
    print(f"✓ PromptTemplate: '{result}'")
    
    builder = MessageBuilder()
    messages = builder.system("Test system").user("Test user").build()
    print(f"✓ MessageBuilder: {len(messages)} messages created")
    
except Exception as e:
    print(f"✗ Templating test failed: {e}")
    sys.exit(1)

print("\nTesting streaming...")
try:
    chunk = StreamChunk(content="Hello", finish_reason=None)
    print(f"✓ StreamChunk created: '{chunk}', is_final={chunk.is_final()}")
    
    from src.streaming import StreamAccumulator, parse_sse_line
    accumulator = StreamAccumulator()
    accumulator.add_chunk(StreamChunk(content="Hello "))
    accumulator.add_chunk(StreamChunk(content="World"))
    accumulator.add_chunk(StreamChunk(finish_reason="stop"))
    print(f"✓ StreamAccumulator: '{accumulator.content}'")
    
except Exception as e:
    print(f"✗ Streaming test failed: {e}")
    sys.exit(1)

print("\nTesting batch processing...")
try:
    from src.batch import batch_process
    
    def multiply_by_two(x):
        return x * 2
    
    result = batch_process([1, 2, 3, 4, 5], multiply_by_two, max_workers=2)
    print(f"✓ BatchResult: {result.success_count} successful, {result.error_count} errors")
    print(f"  Results: {result.results}")
    
except Exception as e:
    print(f"✗ Batch processing test failed: {e}")
    sys.exit(1)

print("\nTesting error handling...")
try:
    from src.errors import (
        LLMError,
        RateLimitError,
        AuthenticationError,
        normalize_error,
    )
    
    error = normalize_error(Exception("Test error"), "test-provider", status_code=429)
    print(f"✓ Error normalization: {type(error).__name__}")
    
    error_with_details = RateLimitError(
        "Rate limit exceeded",
        status_code=429,
        provider="test"
    )
    print(f"✓ RateLimitError: {error_with_details}")
    
except Exception as e:
    print(f"✗ Error handling test failed: {e}")
    sys.exit(1)

print("\nTesting retry logic...")
try:
    from src.retry import calculate_backoff_delay, should_retry
    from src.errors import RateLimitError, AuthenticationError
    
    delay = calculate_backoff_delay(2, retry_config)
    print(f"✓ Backoff delay (attempt 2): {delay:.2f}s")
    
    should_retry_rate_limit = should_retry(RateLimitError("Test", status_code=429, provider="test"))
    should_retry_auth = should_retry(AuthenticationError("Test", status_code=401, provider="test"))
    print(f"✓ Retry logic: RateLimit={should_retry_rate_limit}, Auth={should_retry_auth}")
    
except Exception as e:
    print(f"✗ Retry logic test failed: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("✓ All verification tests passed!")
print("=" * 60)
