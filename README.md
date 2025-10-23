# Provider-Agnostic LLM Client

A flexible and robust Python client library for interacting with multiple Large Language Model (LLM) providers through a unified interface.

## Features

- **Provider-Agnostic Design**: Support for multiple LLM providers (OpenAI, OpenRouter, GLM, Gemini, Claude) through a single interface
- **Configurable Client**: Easy configuration of base URL, model, API key, and other parameters
- **Retry Logic**: Built-in exponential backoff retry mechanism with configurable settings
- **Error Normalization**: Consistent error handling across different providers
- **Streaming Support**: First-class support for streaming completions
- **Batch Processing**: Utilities for processing multiple requests concurrently
- **Prompt Templating**: Helpers for building and managing prompts
- **Timeout Handling**: Configurable request timeouts

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

```python
from src import create_client

# Create a client for OpenAI
client = create_client(
    provider="openai",
    api_key="your-api-key",
    model="gpt-4"
)

# Make a completion request
response = client.complete(
    messages=[
        {"role": "user", "content": "Hello, how are you?"}
    ]
)

print(client.extract_content(response))
```

### Using Different Providers

```python
# OpenRouter
client = create_client(
    provider="openrouter",
    api_key="your-api-key",
    model="anthropic/claude-3-opus"
)

# Claude (Anthropic)
client = create_client(
    provider="claude",
    api_key="your-api-key",
    model="claude-3-opus-20240229"
)

# Gemini (Google)
client = create_client(
    provider="gemini",
    api_key="your-api-key",
    model="gemini-pro"
)

# GLM (Zhipu AI)
client = create_client(
    provider="glm",
    api_key="your-api-key",
    model="4"
)
```

### Streaming Completions

```python
from src import create_client

client = create_client(
    provider="openai",
    api_key="your-api-key",
    model="gpt-4"
)

for chunk in client.stream_complete(
    messages=[{"role": "user", "content": "Write a story"}]
):
    if chunk.content:
        print(chunk.content, end="", flush=True)
```

### Batch Processing

```python
from src import create_client

client = create_client(
    provider="openai",
    api_key="your-api-key",
    model="gpt-4"
)

batch_helper = client.get_batch_helper()

prompts = [
    "What is 2+2?",
    "What is the capital of France?",
    "Who wrote Romeo and Juliet?"
]

result = batch_helper.process_prompts(
    prompts,
    max_workers=3,
    temperature=0.7
)

for i, response in result.get_successful():
    print(f"Prompt {i}: {client.extract_content(response)}")
```

### Custom Configuration

```python
from src import ClientConfig, RetryConfig, LLMClient

retry_config = RetryConfig(
    max_retries=5,
    initial_delay=2.0,
    max_delay=120.0,
    exponential_base=2.0,
    jitter=True
)

config = ClientConfig(
    api_key="your-api-key",
    base_url="https://api.openai.com/v1",
    model="gpt-4",
    timeout=30.0,
    retry_config=retry_config,
    max_tokens=1000,
    temperature=0.7
)

client = LLMClient(config)
```

### Prompt Templates

```python
from src import PromptTemplate, ChatPromptTemplate, MessageBuilder

# Simple template
template = PromptTemplate(
    "Translate the following to $language: $text",
    variables=["language", "text"]
)

prompt = template.format(language="French", text="Hello world")

# Chat template
chat_template = ChatPromptTemplate([
    {"role": "system", "content": "You are a $role"},
    {"role": "user", "content": "$question"}
])

messages = chat_template.format(
    role="helpful assistant",
    question="What is AI?"
)

# Message builder
builder = MessageBuilder()
messages = (builder
    .system("You are a helpful assistant")
    .user("What is the weather?")
    .assistant("I don't have access to weather data")
    .user("Can you help with something else?")
    .build())
```

### Error Handling

```python
from src import (
    create_client,
    RateLimitError,
    AuthenticationError,
    InvalidRequestError,
    TimeoutError,
    APIError
)

client = create_client(
    provider="openai",
    api_key="your-api-key",
    model="gpt-4"
)

try:
    response = client.complete(
        messages=[{"role": "user", "content": "Hello"}]
    )
except RateLimitError as e:
    print(f"Rate limit hit: {e}")
except AuthenticationError as e:
    print(f"Auth failed: {e}")
except TimeoutError as e:
    print(f"Request timed out: {e}")
except APIError as e:
    print(f"API error: {e}")
```

## Architecture

### Core Components

- **LLMClient**: Base client with OpenAI-compatible interface
- **ProviderLLMClient**: Extended client that uses provider adapters
- **ProviderAdapter**: Abstract base class for provider-specific logic
- **RetryConfig**: Configuration for retry behavior with exponential backoff
- **ClientConfig**: Main configuration container

### Provider Adapters

Each provider adapter handles:
- Base URL configuration
- Authentication header formatting
- Request transformation (converting from OpenAI format to provider format)
- Response transformation (converting provider format back to OpenAI format)

Supported providers:
- **OpenAI**: Direct OpenAI API
- **OpenRouter**: Multi-provider routing service
- **GLM**: Zhipu AI's ChatGLM models
- **Gemini**: Google's Gemini models
- **Claude**: Anthropic's Claude models

### Retry Mechanism

The retry mechanism includes:
- Exponential backoff with configurable base and max delay
- Jitter to prevent thundering herd
- Automatic retry on rate limits, timeouts, and API errors
- Skip retry on authentication and invalid request errors

### Streaming

Streaming support includes:
- Server-Sent Events (SSE) parsing
- OpenAI format chunk parsing
- Stream accumulation utilities
- Custom chunk parsers

## Development

### Running Tests

```bash
python -m pytest tests/
```

### Project Structure

```
.
├── src/
│   ├── __init__.py
│   ├── client.py              # Base LLM client
│   ├── provider_client.py     # Provider-aware client
│   ├── config.py              # Configuration models
│   ├── errors.py              # Error classes and normalization
│   ├── retry.py               # Retry logic with backoff
│   ├── streaming.py           # Streaming utilities
│   ├── batch.py               # Batch processing
│   ├── templates.py           # Prompt templating
│   └── adapters/
│       ├── __init__.py
│       ├── base.py            # Adapter interface
│       ├── openrouter.py      # OpenRouter adapter
│       ├── glm.py             # GLM adapter
│       ├── gemini.py          # Gemini adapter
│       └── claude.py          # Claude adapter
├── tests/
├── requirements.txt
├── setup.py
└── README.md
```

## License

MIT License
